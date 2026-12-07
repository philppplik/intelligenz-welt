(() => {
  'use strict';
  const form=document.getElementById('iwl-preview-form');
  if(!form) return;
  const box=document.getElementById('iwl-preview');
  const status=document.getElementById('iwl-preview-status');
  const result=document.getElementById('iwl-preview-result');
  const run=document.getElementById('iwl-preview-submit');
  const pass=document.getElementById('iwl-preview-code');
  const consent=document.getElementById('iwl-preview-ack');
  const text=document.getElementById('iwl-preview-prompt');
  const task=document.getElementById('iwl-preview-task');
  const origin=new URL(box.dataset.origin).origin;
  const options={cache:'no-store',credentials:'omit',redirect:'error',referrerPolicy:'no-referrer'};
  let usable=false, running=false;
  async function check() {
    try {
      const r=await fetch(origin+'/api/free-ai/status',{...options,signal:AbortSignal.timeout(5500)});
      const b=r.ok?await r.json():null;
      usable=b?.available===true && b?.authRequired===true;
    } catch { usable=false; }
    run.disabled=!usable;
    status.textContent=usable?'Die Vorschau ist für eingeladene Tester erreichbar.':'Die Vorschau ist derzeit nicht erreichbar. Die Beispiele oben bleiben nutzbar.';
  }
  form.addEventListener('submit',async e=>{
    e.preventDefault();
    if(!usable || running || !consent.checked || !pass.value || !text.value.trim()) return;
    run.disabled=true;
    running=true;
    result.textContent='';
    status.textContent='Antwort wird erstellt …';
    try {
      const r=await fetch(origin+'/api/free-ai',{...options,method:'POST',
        signal:AbortSignal.timeout(22000),
        headers:{'Content-Type':'application/json','Authorization':'Bearer '+pass.value},
        body:JSON.stringify({task:task.value,text:text.value})});
      if(r.ok) {
        const b=await r.json();
        if(typeof b?.text!=='string' || b.text.length>12000 || !b.text.trim()) throw Error();
        result.textContent=b.text;
        status.textContent='Antwort fertig.';
      } else {
        status.textContent=({401:'Der Zugangscode ist ungültig.',429:'Das Gratis-Kontingent ist gerade erschöpft. Bitte versuch es später noch einmal.',504:'Die Antwort hat zu lange gedauert. Versuch es mit einem kürzeren Text.'})[r.status] || 'Die Antwort ist gerade nicht verfügbar. Die Beispiele funktionieren weiterhin.';
      }
    } catch {
      status.textContent='Die Vorschau ist gerade nicht erreichbar. Es wird nicht automatisch neu versucht.';
    } finally { running=false; run.disabled=!usable; }
  });
  // Prevent a bfcache-restored tab or autofill on another visit from keeping an invite code.
  window.addEventListener('pagehide',()=>{pass.value=''; text.value=''; result.textContent=''; consent.checked=false;});
  check();
})();
