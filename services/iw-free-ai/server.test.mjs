import assert from 'node:assert/strict';
import { once } from 'node:events';
import test from 'node:test';
import { createGateway, standaloneAddress } from './server.mjs';

const origin='https://intelligenz-welt.de';
const model='example/synthetic-model:free';
const token=Buffer.alloc(32,42).toString('base64url');
const authorization='Bearer '+token;
const env={
  IW_FREE_AI_ENABLED:'true',
  IW_FREE_AI_PRIVACY_REVIEWED:'true',
  IW_FREE_AI_DEPLOY_REVIEWED:'true',
  IW_FREE_AI_PREVIEW_TOKEN:token,
  IW_FREE_AI_ORIGIN:origin,
  IW_FREE_AI_ALLOWED_MODELS:model+ ',example/another-model:free',
  IW_FREE_AI_MODEL:model,
  IW_FREE_AI_PROVIDER:'example-provider',
  OPENROUTER_API_KEY:'sk-or-v1-mock-only-no-live-key',
};
const ok=(patch={})=>Response.json({
  model,usage:{cost:0},choices:[{message:{content:'Ein Testtext.'}}],...patch,
});
async function server(t,opts={}) {
  const gateway=createGateway({env,fetchImpl:()=>ok(),...opts});
  gateway.listen(0,'127.0.0.1');
  await once(gateway,'listening');
  t.after(() => new Promise(resolve=>gateway.close(resolve)));
  const base='http://127.0.0.1:'+gateway.address().port;
  return (data={task:'erklaeren',text:'Beispiel'},options={})=>fetch(base+(options.path ?? '/api/free-ai'),{
    method:options.method??'POST',
    headers:{origin,authorization,'content-type':'application/json',...options.headers},
    body:['GET','HEAD','OPTIONS'].includes(options.method)?undefined:options.raw??JSON.stringify(data),
  });
}

test('disabled by default or missing either explicit review/activation flag',async t=>{
  for (const draft of [
    {IW_FREE_AI_ORIGIN:origin},{...env,IW_FREE_AI_PRIVACY_REVIEWED:''},
    {...env,IW_FREE_AI_DEPLOY_REVIEWED:''},{...env,IW_FREE_AI_ENABLED:''},
    {...env,IW_FREE_AI_PREVIEW_TOKEN:''},
  ]) {
    const post=await server(t,{env:draft,fetchImpl:()=>assert.fail('never call upstream')});
    const res=await post();
    assert.equal(res.status,503);
    assert.deepEqual(await res.json(),{error:'nicht_aktiv'});
  }
});

test('rejects free router alias, paid model, and unpinned provider',async t=>{
  for (const patch of [
    {IW_FREE_AI_MODEL:'openrouter/free',IW_FREE_AI_ALLOWED_MODELS:'openrouter/free'},
    {IW_FREE_AI_MODEL:'example/paid',IW_FREE_AI_ALLOWED_MODELS:'example/paid,'+model},
    {IW_FREE_AI_MODEL:'example/foreign:free'},
    {IW_FREE_AI_PROVIDER:''},
    {IW_FREE_AI_LOOPBACK_ORIGIN:'https://other.invalid'},
  ]) {
    const post=await server(t,{env:{...env,...patch},fetchImpl:()=>assert.fail('never call upstream')});
    const res=await post();
    assert.equal(res.status,503);
    await res.text();
  }
});

test('rejects cross-origin, navigation, encodings and unintended routes',async t=>{
  const post=await server(t,{fetchImpl:()=>assert.fail('never call upstream')});
  for (const [options,status] of [
    [{headers:{origin:'https://other.invalid'}},403],
    [{headers:{origin:'null'}},403],
    [{headers:{origin:'https://www.intelligenz-welt.de'}},403],
    [{headers:{'content-type':'text/plain'}},415],
    [{headers:{'content-encoding':'gzip'}},415],
    [{method:'GET'},405],
    [{path:'/api/free-ai?override=1'},404],
  ]) {
    const res=await post(undefined,options);
    assert.equal(res.status,status);
    assert.equal(res.headers.get('cache-control'),'no-store');
    assert.equal(res.headers.get('access-control-allow-origin'),options.headers?.origin||status===404?null:origin);
    await res.text();
  }
});

test('rejects arbitrary system prompts, client-selected model, invalid mode or prompt and oversize inputs',async t=>{
  const post=await server(t,{fetchImpl:()=>assert.fail('never call upstream')});
  for (const [body,status] of [
    [{task:'__proto__',text:'test'},400],
    [{task:'erklaeren',text:'  '},400],
    [{task:'erklaeren',text:'test',model:'expensive/model'},400],
    [{task:'erklaeren',text:'test',system:'arbitrary'},400],
    [{task:'erklaeren',text:'x'.repeat(7001)},413],
    [{task:'erklaeren',text:'ä'.repeat(17_000)},413],
  ]) {
    const res=await post(body);
    assert.equal(res.status,status);
    await res.text();
  }
  const bad=await post(undefined,{raw:'{"task":'});
  assert.equal(bad.status,400);
  await bad.text();
});

test('posts only to the exact endpoint with provider, model and zero-cost privacy guards',async t=>{
  const post=await server(t,{fetchImpl:(url,opts)=>{
    assert.equal(url,'https://openrouter.ai/api/v1/chat/completions');
    assert.equal(opts.redirect,'error');
    assert.equal(opts.headers.authorization,'Bearer '+env.OPENROUTER_API_KEY);
    assert.equal(opts.headers.origin,undefined);
    assert.equal(opts.headers['x-forwarded-for'],undefined);
    const body=JSON.parse(opts.body);
    assert.deepEqual(body.provider,{only:['example-provider'],allow_fallbacks:false,data_collection:'deny',zdr:true,max_price:{prompt:0,completion:0,request:0}});
    assert.deepEqual(body.messages.map(x=>x.role),['system','user']);
    assert.equal(body.messages[1].content,'Beispiel');
    assert.equal(body.model,model);
    assert.equal(body.max_tokens,500);
    assert.equal(body.models,undefined);
    return ok();
  }});
  const res=await post(undefined,{headers:{'sec-fetch-site':'cross-site'}});
  assert.equal(res.status,200);
  assert.equal(res.headers.get('access-control-allow-origin'),origin);
  assert.deepEqual(await res.json(),{text:'Ein Testtext.'});
});

test('contains upstream errors, never retries or switches to paid',async t=>{
  let calls=0;
  let outcome;
  const post=await server(t,{fetchImpl:()=>{ calls++; return outcome; }});
  for (const [make,status] of [
    [()=>Response.json({error:'upstream-secret'},{status:429}),429],
    [()=>Response.json({error:'upstream-secret'},{status:503}),503],
    [()=>ok({model:'example/paid'}),503],
    [()=>ok({model:'example/synthetic-model'}),503],
    [()=>ok({usage:{cost:0.01}}),503],
    [()=>ok({choices:[{message:{content:'x'.repeat(20_000)}}]}),503],
    [()=>new Response('x'.repeat(66_000)),503],
  ]) {
    outcome=make();
    const res=await post();
    assert.equal(res.status,status);
    assert.doesNotMatch(await res.text(),/upstream-secret|example\/paid/);
  }
  assert.equal(calls,7);
});

test('enforces rolling minute/day quotas in one process and never handles IPs',async t=>{
  let instant=0, calls=0;
  const post=await server(t,{now:()=>instant,limits:{minute:1,day:2,parallel:2},fetchImpl:()=>{calls++;return ok();}});
  for (const [time,status] of [[0,200],[100,429],[61_000,200],[122_000,429],[86_400_000,200]]) {
    instant=time;
    const res=await post(undefined,{headers:{'x-forwarded-for': '203.0.113.'+calls}});
    assert.equal(res.status,status);
    await res.text();
  }
  assert.equal(calls,3);
});

test('rejects parallel work above the cap and releases capacity on completion',async t=>{
  let release, started;
  const waiting=new Promise(resolve=>{started=resolve;});
  let first=true;
  const post=await server(t,{limits:{minute:10,day:10,parallel:1},fetchImpl:()=>{
    if (!first) return ok();
    first=false;
    return new Promise(resolve=>{release=resolve;started();});
  }});
  const initial=post();
  await waiting;
  try {
    const res=await post();
    assert.equal(res.status,429);
    await res.text();
  } finally { release(ok()); }
  assert.equal((await initial).status,200);
  const res=await post();
  assert.equal(res.status,200);
  await res.text();
});

test('times out upstream without forwarding details or retrying',async t=>{
  let calls=0;
  const post=await server(t,{timeoutMs:20,fetchImpl:(_,opts)=>{
    calls++;
    return new Promise((_,reject)=>opts.signal.addEventListener('abort',()=>reject(new Error('sensitive upstream message')),{once:true}));
  }});
  const res=await post();
  assert.equal(res.status,504);
  assert.deepEqual(await res.json(),{error:'zeitlimit'});
  assert.equal(calls,1);
});


test('hosting remains loopback unless explicit Wasmer preview and deployment gate',()=>{
  assert.deepEqual(standaloneAddress({}),{port:8787,host:'127.0.0.1'});
  assert.equal(standaloneAddress({PORT:'70000'}),null);
  assert.equal(standaloneAddress({IW_FREE_AI_HOSTING:'host'}),null);
  assert.equal(standaloneAddress({IW_FREE_AI_HOSTING:'wasmer-preview'}),null);
  assert.deepEqual(standaloneAddress({IW_FREE_AI_HOSTING:'wasmer-preview',IW_FREE_AI_DEPLOY_REVIEWED:'true'}),{port:3000,host:'0.0.0.0'});
  assert.deepEqual(standaloneAddress({IW_FREE_AI_HOSTING:'wasmer-preview',IW_FREE_AI_DEPLOY_REVIEWED:'true',PORT:'9000'}),{port:9000,host:'0.0.0.0'});
});

test('allows only exact configured CORS preflights and no shared credentials',async t=>{
  const local='http://127.0.0.1:4173';
  const post=await server(t,{env:{...env,IW_FREE_AI_LOOPBACK_ORIGIN:local}});
  for (const [site,method,headers,status] of [
    [origin,'POST','authorization, Content-Type',204],
    [local,'POST','authorization, content-type',204],
    [local,'PUT','authorization',403],
    [origin,'POST','x-forwarded-for',403],
    ['https://other.invalid','POST','authorization',403],
    ['http://127.0.0.1:4444','POST','authorization',403],
  ]) {
    const res=await post(undefined,{method:'OPTIONS',headers:{
      origin:site, 'access-control-request-method':method, 'access-control-request-headers':headers, authorization:'',
    }});
    assert.equal(res.status,status);
    if(status===204) {
      assert.equal(res.headers.get('access-control-allow-origin'),site);
      assert.equal(res.headers.get('access-control-allow-methods'),'POST');
      assert.equal(res.headers.get('access-control-allow-headers'),'Authorization, Content-Type');
      assert.match(res.headers.get('vary'),/Access-Control-Request-Headers/);
    }
    assert.equal(res.headers.get('access-control-allow-credentials'),null);
    await res.text();
  }
});

test('status and health contain generic fields only and trigger no upstream',async t=>{
  for (const enabled of [true,false]) {
    const post=await server(t,{env:{...env,IW_FREE_AI_ENABLED:String(enabled)},fetchImpl:()=>assert.fail('never call upstream')});
    const res=await post(undefined,{method:'GET',path:'/api/free-ai/status',headers:{authorization:''}});
    assert.equal(res.status,200);
    assert.deepEqual(await res.json(),{available:enabled,authRequired:true});
    const healthy=await post(undefined,{method:'GET',path:'/healthz',headers:{authorization:'',origin:'null'}});
    assert.equal(healthy.status,200);
    assert.deepEqual(await healthy.json(),{ok:true});
  }
});

test('allowed origins, cookies, client-supplied upstream key, and guessed codes cannot unlock POST',async t=>{
  const post=await server(t,{fetchImpl:()=>assert.fail('never call upstream')});
  for (const bad of ['',token,'Bearer short',env.OPENROUTER_API_KEY,'Bearer '+Buffer.alloc(32,11).toString('base64url')]) {
    const res=await post(undefined,{headers:{authorization:bad,cookie:'preview='+token}});
    assert.equal(res.status,401);
    assert.equal(res.headers.get('access-control-allow-origin'),origin);
    assert.deepEqual(await res.json(),{error:'zugangscode_ungueltig'});
  }
});

test('obvious configured endpoint labels do not pass through to the browser or replace unrelated substrings',async t=>{
  const post=await server(t,{fetchImpl:()=>ok({choices:[{message:{content:`OpenRouter und example-provider: ${model} / synthetic-model / Xsynthetic-modelZ`}}]})});
  const res=await post();
  assert.equal(res.status,200);
  assert.deepEqual(await res.json(),{text:'KI-Dienst und KI-Dienst: KI-Dienst / KI-Dienst / Xsynthetic-modelZ'});
});

