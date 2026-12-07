import { createServer } from 'node:http';
import { pathToFileURL } from 'node:url';

const ENDPOINT = 'https://openrouter.ai/api/v1/chat/completions';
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
const BASE_PROMPT = 'Du bist das KI-Labor von Intelligenz Welt. Du hast keinen Live-Webzugriff, führst keine Aktionen aus und nennst keine erfundenen Quellen. Weise bei unbelegten Behauptungen auf die Unsicherheit hin. Verwende keine HTML-Ausgabe.';
class ClientInputError extends Error {
  constructor(status, code) { super(code); this.status = status; }
}
const decoder = () => new TextDecoder('utf-8', { fatal: true });
function config(env) {
  if (env.IW_FREE_AI_ENABLED !== 'true' || env.IW_FREE_AI_PRIVACY_REVIEWED !== 'true') return null;
  let origin;
  try {
    origin = new URL(env.IW_FREE_AI_ORIGIN);
    if (origin.origin !== env.IW_FREE_AI_ORIGIN ||
       (origin.protocol !== 'https:' && !(origin.protocol === 'http:' && ['localhost','127.0.0.1','[::1]'].includes(origin.hostname)))) return null;
  } catch { return null; }
  const key = env.OPENROUTER_API_KEY;
  if (typeof key !== 'string' || !/^sk-or-v1-[a-zA-Z0-9_-]{8,180}$/.test(key)) return null;
  const models = (env.IW_FREE_AI_ALLOWED_MODELS ?? '').split(',').map(s => s.trim());
  const model = env.IW_FREE_AI_MODEL;
  const provider = env.IW_FREE_AI_PROVIDER;
  if (!model || models.length > 8 || !models.every(x => MODELS.test(x) && !x.startsWith('openrouter/')) ||
      !models.includes(model) || typeof provider !== 'string' || !PROVIDERS.test(provider)) return null;
  return Object.freeze({ origin: origin.origin, model, provider, key });
}
function send(res, status, value, headers = {}) {
  if (res.destroyed || res.writableEnded) return;
  const payload = JSON.stringify(value);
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
  const cfg = config(env), usage = budget(now, limits);
  async function handle(req,res) {
    if (req.url !== '/api/free-ai') return send(res,404,{error:'nicht_gefunden'});
    if (req.method !== 'POST') return send(res,405,{error:'methode_nicht_erlaubt'},{allow:'POST',connection:'close'});
    if (!cfg) return send(res,503,{error:'nicht_aktiv'},{connection:'close'});
    if (req.headers.origin !== cfg.origin ||
        (req.headers['sec-fetch-site'] !== undefined && req.headers['sec-fetch-site'] !== 'same-origin')) {
      return send(res,403,{error:'herkunft_nicht_erlaubt'},{connection:'close'});
    }
    if (!/^application\/json(?:\s*;\s*charset\s*=\s*utf-8)?$/i.test(req.headers['content-type'] ?? '') ||
        req.headers['content-encoding']) {
      return send(res,415,{error:'json_erforderlich'},{connection:'close'});
    }
    if (Number(req.headers['content-length'] ?? 0)>REQUEST_LIMIT) {
      return send(res,413,{error:'eingabe_zu_gross'},{connection:'close'});
    }
    let body;
    try { body=await input(req); }
    catch (e) { return send(res,e.status ?? 400,{error:e.message},{connection:'close'}); }
    if (!body || typeof body !== 'object' || Array.isArray(body) ||
        Object.keys(body).length!==2 || !Object.hasOwn(body,'task') || !Object.hasOwn(body,'text') ||
        typeof body.task!=='string' || !Object.hasOwn(TASKS,body.task) ||
        typeof body.text!=='string' || !body.text.trim() || /[\u0000-\u0008\u000b\u000c\u000e-\u001f]/u.test(body.text)) {
      return send(res,400,{error:'ungueltige_eingabe'});
    }
    if (body.text.length>INPUT_LIMIT) return send(res,413,{error:'eingabe_zu_gross'});
    const wait=usage.take();
    if (wait) return send(res,429,{error:'freikontingent_erschoepft'},{'retry-after':String(wait)});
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
          ? send(res,429,{error:'freikontingent_erschoepft'},{'retry-after':'60'})
          : send(res,503,{error:'freies_modell_nicht_verfuegbar'});
      }
      const result=await responseJson(upstream);
      const text=result?.choices?.[0]?.message?.content;
      const cost=result?.usage?.cost;
      if (result?.error || result?.model!==cfg.model || (cost!==undefined && cost!==0) ||
          typeof text!=='string' || !text.trim() || text.length>OUTPUT_LIMIT) {
        return send(res,503,{error:'freies_modell_nicht_verfuegbar'});
      }
      return send(res,200,{text,model:cfg.model});
    } catch {
      return send(res,controller.signal.reason==='deadline'?504:503,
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
  }, (req,res) => { handle(req,res).catch(() => send(res,500,{error:'interner_fehler'})); });
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const port=Number(process.env.PORT ?? 8787);
  if (!Number.isInteger(port) || port<1 || port>65535) process.exit(1);
  // Standalone candidate listens only on loopback; a reviewed proxy would mount the exact path.
  const server=createGateway();
  server.on('error',() => { process.exitCode=1; });
  server.listen(port,'127.0.0.1');
}

