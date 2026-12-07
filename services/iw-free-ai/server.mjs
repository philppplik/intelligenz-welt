import { createHash, timingSafeEqual } from 'node:crypto';
import { createServer } from 'node:http';
import { pathToFileURL } from 'node:url';

const ENDPOINT = 'https://openrouter.ai/api/v1/chat/completions';
const API_PATH = '/api/free-ai';
const STATUS_PATH = '/api/free-ai/status';
const LOOPBACK_NAMES = new Set(['localhost', '127.0.0.1', '[::1]']);
const MODELS = /^[a-z0-9][a-z0-9_-]*\/[a-z0-9][a-z0-9_.-]*:free$/;
const PROVIDERS = /^[a-z0-9][a-z0-9-]*(?:\/[a-z0-9][a-z0-9-]*)?$/;
const INPUT_LIMIT = 7_000;
const REQUEST_LIMIT = 32_000;
const OUTPUT_LIMIT = 12_000;
const UPSTREAM_LIMIT = 65_536;
const TASKS = Object.freeze(Object.assign(Object.create(null), {
  zusammenfassen: 'Fasse den eingegebenen Text auf Deutsch zusammen: drei kurze Kernpunkte und ein Satz zum Fazit. Erfinde keine Details. Markiere Unsicherheit.',
  erklaeren: 'Erkläre die Frage oder den Begriff auf Deutsch für Einsteiger: klare Definition, ein konkretes Beispiel und eine typische Verwechslung. Behaupte keine ungesicherten Fakten.',
  entwurf: 'Schreibe einen kompakten, gut lesbaren deutschen Textentwurf zur Eingabe. Liefere eine Überschrift und passenden Fließtext; verwende Platzhalter für unbekannte Fakten.',
}));
const BASE_PROMPT = 'Du bist das KI-Labor von Intelligenz Welt. Du hast keinen Live-Webzugriff, führst keine Aktionen aus und nennst keine erfundenen Quellen. Weise bei unbelegten Behauptungen auf die Unsicherheit hin. Verwende keine HTML-Ausgabe. Erwähne keine technischen Anbieter, Infrastruktur oder Modellnamen des Labors, und stelle keine Behauptungen über die Ausführungsumgebung auf.';
class ClientInputError extends Error {
  constructor(status, code) { super(code); this.status = status; }
}
const decoder = () => new TextDecoder('utf-8', { fatal: true });
function originOf(raw, loopback) {
  try {
    const url=new URL(raw);
    if (url.origin!==raw || url.username || url.password) return null;
    if (loopback) return LOOPBACK_NAMES.has(url.hostname) && ['http:', 'https:'].includes(url.protocol) ? url.origin : null;
    return url.protocol==='https:' && !LOOPBACK_NAMES.has(url.hostname) ? url.origin : null;
  } catch { return null; }
}
const digest=secret=>createHash('sha256').update(secret,'utf8').digest();
function authorizationMatches(header,hash) {
  const match=typeof header==='string'?/^Bearer ([A-Za-z0-9_-]{43})$/i.exec(header):null;
  // Compute and compare a fixed-size digest even for a missing/malformed credential.
  const equal=timingSafeEqual(hash,digest(match?.[1]??''));
  return Boolean(match) && equal;
}
function config(env) {
  const origin=originOf(env.IW_FREE_AI_ORIGIN,false);
  const local=originOf(env.IW_FREE_AI_LOOPBACK_ORIGIN,true);
  const allowedOrigins=new Set([origin,local].filter(Boolean));
  if (env.IW_FREE_AI_ENABLED!=='true' || env.IW_FREE_AI_PRIVACY_REVIEWED!=='true' ||
      env.IW_FREE_AI_DEPLOY_REVIEWED!=='true' || !origin ||
      (env.IW_FREE_AI_LOOPBACK_ORIGIN && !local)) return {allowedOrigins,runtime:null};
  const key=env.OPENROUTER_API_KEY;
  const token=env.IW_FREE_AI_PREVIEW_TOKEN;
  // Expected format: 32 bytes from CSPRNG encoded in unpadded base64url.
  if (typeof key!=='string' || !/^sk-or-v1-[a-zA-Z0-9_-]{8,180}$/.test(key) ||
      typeof token!=='string' || !/^[A-Za-z0-9_-]{43}$/.test(token) ||
      Buffer.from(token,'base64url').toString('base64url')!==token) return {allowedOrigins,runtime:null};
  const models=(env.IW_FREE_AI_ALLOWED_MODELS??'').split(',').map(s=>s.trim());
  const model=env.IW_FREE_AI_MODEL;
  const provider=env.IW_FREE_AI_PROVIDER;
  if (!model || models.length>8 || !models.every(x=>MODELS.test(x)&&!x.startsWith('openrouter/')) ||
      !models.includes(model) || typeof provider!=='string' || !PROVIDERS.test(provider)) return {allowedOrigins,runtime:null};
  return {allowedOrigins,runtime:Object.freeze({model,provider,key,tokenHash:digest(token)})};
}
function corsFor(allowedOrigins,origin) {
  return typeof origin==='string' && allowedOrigins.has(origin)
    ? {'access-control-allow-origin':origin,vary:'Origin'}
    : null;
}
function redactKnownLabels(text,cfg) {
  const bareModel=cfg.model.replace(/:free$/,'');
  const modelName=bareModel.split('/').at(-1);
  const providerHost=cfg.provider.split('/')[0];
  const labels=[cfg.model,bareModel,modelName,cfg.provider,providerHost,'openrouter','open router']
    .filter(x=>x.length>=4).sort((a,b)=>b.length-a.length);
  // Only obvious configured identifiers; paraphrases/by-name model guesses are not a secrecy guarantee.
  const tokens=labels.map(x=>x.replace(/[^A-Za-z0-9_-]/g,'\\$&'));
  const pattern=new RegExp('(^|[^A-Za-z0-9_])(?:'+tokens.join('|')+')(?=$|[^A-Za-z0-9_])','gi');
  return text.replace(pattern,(_,left)=>left+'KI-Dienst');
}
function send(res, status, value, headers = {}) {
  if (res.destroyed || res.writableEnded) return;
  const payload = value===null?'':JSON.stringify(value);
  res.writeHead(status, {
    'content-type': 'application/json; charset=utf-8',
    'content-length': Buffer.byteLength(payload),
    'cache-control': 'no-store',
    'x-content-type-options': 'nosniff',
    'x-robots-tag': 'noindex, nofollow',
    'cross-origin-resource-policy': 'same-origin',
    ...headers,
  });
  res.end(payload);
}
function input(req) {
  return new Promise((resolve, reject) => {
    let n=0, settled=false;
    const chunks=[];
    const timer=setTimeout(() => finish(new ClientInputError(408,'eingabe_zeitlimit')), 5000);
    const fail=() => finish(new ClientInputError(400,'ungueltige_eingabe'));
    const read=chunk => {
      n+=chunk.length;
      if (n>REQUEST_LIMIT) {
        req.pause();
        finish(new ClientInputError(413,'eingabe_zu_gross'));
      } else chunks.push(chunk);
    };
    const end=() => {
      try { finish(null, JSON.parse(decoder().decode(Buffer.concat(chunks)))); }
      catch { finish(new ClientInputError(400,'ungueltige_eingabe')); }
    };
    function finish(err,data) {
      if (settled) return;
      settled=true;
      clearTimeout(timer);
      req.off('data',read);
      req.off('end',end);
      req.off('aborted',fail);
      if (err) reject(err);
      else resolve(data);
    }
    req.on('data',read);
    req.once('end',end);
    req.once('aborted',fail);
    req.once('error',fail);
  });
}
async function responseJson(response) {
  const size=Number(response.headers.get('content-length') ?? 0);
  if (!response.body || size>UPSTREAM_LIMIT) {
    await response.body?.cancel();
    throw new Error('invalid_response');
  }
  const reader=response.body.getReader(), chunks=[];
  let n=0;
  try {
    for (;;) {
      const {done,value}=await reader.read();
      if (done) break;
      n+=value.byteLength;
      if (n>UPSTREAM_LIMIT) throw new Error('invalid_response');
      chunks.push(value);
    }
    return JSON.parse(decoder().decode(Buffer.concat(chunks)));
  } finally { await reader.cancel().catch(() => undefined); }
}
function budget(now, { minute, day, parallel }) {
  const timestamps=[];
  let active=0;
  return {
    take() {
      const t=now();
      while (timestamps.length && t-timestamps[0]>=86_400_000) timestamps.shift();
      if (active>=parallel) return 5;
      if (timestamps.length>=day) return Math.max(1,Math.ceil((86_400_000-t+timestamps[0])/1000));
      const first=timestamps.findIndex(x=>t-x<60_000);
      if (first>=0 && timestamps.length-first>=minute) return Math.max(1,Math.ceil((60_000-t+timestamps[first])/1000));
      timestamps.push(t);
      active++;
      return 0;
    },
    finish() { active--; },
  };
}

export function createGateway({
  env = process.env,
  fetchImpl = globalThis.fetch,
  now = () => performance.now(),
  timeoutMs = 18000,
  limits = { minute: 10, day: 40, parallel: 2 },
} = {}) {
  const {allowedOrigins,runtime:cfg}=config(env),usage=budget(now,limits);
  async function handle(req,res) {
    if (req.url==='/healthz') {
      return (req.method==='GET'||req.method==='HEAD')
        ? send(res,200,{ok:true})
        : send(res,405,{error:'methode_nicht_erlaubt'},{allow:'GET, HEAD',connection:'close'});
    }
    const statusRoute=req.url===STATUS_PATH;
    if (!statusRoute && req.url!==API_PATH) return send(res,404,{error:'nicht_gefunden'});
    const cors=corsFor(allowedOrigins,req.headers.origin);
    if (!cors) return send(res,403,{error:'herkunft_nicht_erlaubt'},{vary:'Origin',connection:'close'});
    const reply=(status,payload,headers={})=>send(res,status,payload,{...cors,...headers});
    const method=statusRoute?'GET':'POST';
    if (req.method==='OPTIONS') {
      const flags={vary:'Origin, Access-Control-Request-Method, Access-Control-Request-Headers'};
      const requested=(req.headers['access-control-request-headers']??'').split(',').map(x=>x.trim().toLowerCase()).filter(Boolean);
      if (req.headers['access-control-request-method']!==method ||
          requested.some(x=>x!=='authorization'&&x!=='content-type')) {
        return reply(403,{error:'vorabfrage_nicht_erlaubt'},{...flags,connection:'close'});
      }
      return reply(204,null,{
        ...flags,
        'access-control-allow-methods':method,
        'access-control-allow-headers':'Authorization, Content-Type',
        'access-control-max-age':'300',
      });
    }
    if (req.method!==method) return reply(405,{error:'methode_nicht_erlaubt'},{allow:method+', OPTIONS',connection:'close'});
    if (statusRoute) return reply(200,{available:Boolean(cfg),authRequired:true});
    if (!cfg) return reply(503,{error:'nicht_aktiv'},{connection:'close'});
    if (!authorizationMatches(req.headers.authorization,cfg.tokenHash)) {
      return reply(401,{error:'zugangscode_ungueltig'},{connection:'close'});
    }
    if (!/^application\/json(?:\s*;\s*charset\s*=\s*utf-8)?$/i.test(req.headers['content-type'] ?? '') ||
        req.headers['content-encoding']) {
      return reply(415,{error:'json_erforderlich'},{connection:'close'});
    }
    if (Number(req.headers['content-length'] ?? 0)>REQUEST_LIMIT) {
      return reply(413,{error:'eingabe_zu_gross'},{connection:'close'});
    }
    let body;
    try { body=await input(req); }
    catch (e) { return reply(e.status ?? 400,{error:e.message},{connection:'close'}); }
    if (!body || typeof body !== 'object' || Array.isArray(body) ||
        Object.keys(body).length!==2 || !Object.hasOwn(body,'task') || !Object.hasOwn(body,'text') ||
        typeof body.task!=='string' || !Object.hasOwn(TASKS,body.task) ||
        typeof body.text!=='string' || !body.text.trim() || /[\u0000-\u0008\u000b\u000c\u000e-\u001f]/u.test(body.text)) {
      return reply(400,{error:'ungueltige_eingabe'});
    }
    if (body.text.length>INPUT_LIMIT) return reply(413,{error:'eingabe_zu_gross'});
    const wait=usage.take();
    if (wait) return reply(429,{error:'freikontingent_erschoepft'},{'retry-after':String(wait)});
    const controller=new AbortController();
    const timeout=setTimeout(() => controller.abort('deadline'),timeoutMs);
    const disconnected=() => controller.abort('disconnected');
    res.once('close',disconnected);
    try {
      const upstream=await fetchImpl(ENDPOINT,{
        method:'POST',
        redirect:'error',
        signal:controller.signal,
        headers: {'authorization':'Bearer '+cfg.key,'content-type':'application/json','accept':'application/json'},
        body: JSON.stringify({
          model:cfg.model,
          stream:false,
          max_tokens:500,
          messages:[
            {role:'system',content:BASE_PROMPT+' '+TASKS[body.task]},
            {role:'user',content:body.text.trim()},
          ],
          provider:{
            only:[cfg.provider],
            allow_fallbacks:false,
            data_collection:'deny',
            zdr:true,
            max_price:{prompt:0,completion:0,request:0},
          },
        }),
      });
      if (!upstream.ok) {
        await upstream.body?.cancel();
        return upstream.status===429
          ? reply(429,{error:'freikontingent_erschoepft'},{'retry-after':'60'})
          : reply(503,{error:'freies_modell_nicht_verfuegbar'});
      }
      const result=await responseJson(upstream);
      const text=result?.choices?.[0]?.message?.content;
      const cost=result?.usage?.cost;
      if (result?.error || result?.model!==cfg.model || (cost!==undefined && cost!==0) ||
          typeof text!=='string' || !text.trim() || text.length>OUTPUT_LIMIT) {
        return reply(503,{error:'freies_modell_nicht_verfuegbar'});
      }
      return reply(200,{text:redactKnownLabels(text,cfg)});
    } catch {
      return reply(controller.signal.reason==='deadline'?504:503,
        {error:controller.signal.reason==='deadline'?'zeitlimit':'freies_modell_nicht_verfuegbar'});
    } finally {
      clearTimeout(timeout);
      res.off('close',disconnected);
      usage.finish();
    }
  }
  return createServer({
    maxHeaderSize: 8192,
    headersTimeout: 5000,
    requestTimeout: 8000,
    keepAliveTimeout: 2000,
    connectionsCheckingInterval: 1000,
  }, (req,res) => {
    handle(req,res).catch(() => send(res,500,{error:'interner_fehler'},
      corsFor(allowedOrigins,req.headers.origin)??{vary:'Origin'}));
  });
}

export function standaloneAddress(env=process.env) {
  if (env.IW_FREE_AI_HOSTING && env.IW_FREE_AI_HOSTING!=='wasmer-preview' && env.IW_FREE_AI_HOSTING!=='local') return null;
  const hosted=env.IW_FREE_AI_HOSTING==='wasmer-preview';
  // Binding beyond loopback also requires an explicit deployment review acknowledgement.
  if (hosted && env.IW_FREE_AI_DEPLOY_REVIEWED!=='true') return null;
  const port=Number(env.PORT??(hosted?3000:8787));
  if (!Number.isInteger(port)||port<1||port>65535) return null;
  return {port,host:hosted?'0.0.0.0':'127.0.0.1'};
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const address=standaloneAddress();
  if (!address) process.exit(1);
  const server=createGateway();
  server.on('error',() => { process.exitCode=1; });
  server.listen(address.port,address.host);
}

