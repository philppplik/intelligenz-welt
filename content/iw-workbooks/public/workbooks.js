(() => {
  'use strict';
  const main=document.querySelector('[data-wb-api]');
  if(!main)return;
  const api=main.dataset.wbApi;
  const get=(id)=>document.getElementById(id);
  const el=(tag,val)=>{const a=document.createElement(tag);if(val!==undefined)a.textContent=val;return a;};
  const slugOk=(s)=>typeof s==='string' && /^[a-z0-9]+(?:-[a-z0-9]+)*$/.test(s) && s.length<=45;
  const dateOk=(s)=>typeof s==='string' && /^\d{4}-\d{2}-\d{2}$/.test(s);
  function tokens(){
    const out=[];
    const read=(storage,key)=>{
      try{
        const o=JSON.parse(storage.getItem(key)||'null');
        if(o&&o.exp>Date.now()&&typeof o.k==='string')out.push(o.k);
      }catch(_){}
    };
    read(sessionStorage,'iw-wb-session-v1');
    read(localStorage,'iw-lw-k');
    return [...new Set(out)];
  }
  function keepForTab(token){
    try{sessionStorage.setItem('iw-wb-session-v1',JSON.stringify({k:token,exp:Date.now()+3600000}));}catch(_){}
  }
  async function req(path,{token,body}={}){
    const headers={Accept:'application/json'};
    if(token)headers.Authorization='Bearer '+token;
    if(body)headers['Content-Type']='application/json';
    return fetch(api+path,{method:body?'POST':'GET',headers,body:body?JSON.stringify(body):undefined,cache:'no-store',credentials:'omit'});
  }
  async function file(path,token,name){
    const r=await req(path,{token});
    if(!r.ok||!/^application\/pdf\b/i.test(r.headers.get('content-type')||''))throw Error('Kein PDF');
    const blob=await r.blob();
    const ref=URL.createObjectURL(blob);
    const a=el('a');a.href=ref;a.download=name;document.body.append(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(ref),60000);
  }
  function bindFile(b,status,task){
    b.addEventListener('click',async()=>{
      b.disabled=true;
      try{await task();status.textContent='Der Download wurde gestartet.'}
      catch(_){status.textContent='Download nicht verfügbar. Öffne das Archiv neu oder fordere einen neuen Link an.'}
      finally{b.disabled=false}
    });
  }
  function dd(d){return d.split('-').reverse().join('.')}
  async function archive(token){
    const r=await req('/archive-status',{token});
    if(!r.ok)return false;
    const access=await r.json();if(!access.ok)return false;
    const res=await fetch('/assets/workbooks/catalog.json',{credentials:'omit'});
    if(!res.ok)throw Error('Katalog nicht erreichbar');
    const cat=await res.json();
    const allowed=new Set((access.workbooks||[]).map(x=>x.slug).filter(slugOk));
    const days=(access.dailyDates||[]).filter(dateOk);
    const dailyRows=days.sort().reverse().map(d=>({kind:'daily',date:d,title:'Tagesausgabe vom '+dd(d),slug:d}));
    const books=cat.workbooks.filter(x=>allowed.has(x.slug)).map(x=>({...x,date:dateOk(x.published)?x.published:'2026-12-07',kind:x.group==='ki-benchmarks'?'analysis':x.group==='ki-modelle'?'model':x.group==='unternehmen'?'company':'workbook'}));
    // Keep the new collections discoverable even when the daily archive has hundreds of entries.
    const rows=[...dailyRows.slice(0,1),...books,...dailyRows.slice(1)];
    const section=get('iw-wb-library'),entry=get('iw-wb-entry');if(entry)entry.hidden=true;
    const search=get('iw-wb-search'),kind=get('iw-wb-kind'),month=get('iw-wb-month'),count=get('iw-wb-count'),results=get('iw-wb-results');
    while(month.options.length>1)month.remove(1);
    for(const m of [...new Set(rows.map(x=>x.date.slice(0,7)))].sort().reverse()){
      const opt=el('option',m.slice(5)+'.'+m.slice(0,4));opt.value=m;month.append(opt);
    }
    const normalized=(s)=>String(s||'').toLocaleLowerCase('de-DE').normalize('NFD').replace(/[\u0300-\u036f]/g,'');
    const update=()=>{
      const q=normalized(search.value.trim()).split(/\s+/).filter(Boolean);
      const matched=rows.filter(x=>(!kind.value||x.kind===kind.value)&&(!month.value||(x.date||'').startsWith(month.value))&&q.every(word=>normalized([x.name,x.title,x.deck,x.date,dd(x.date),...(x.chapters||[])].join(' ')).includes(word)));
      results.replaceChildren();
      count.textContent=matched.length===1?'1 Treffer':matched.length+' Treffer';
      if(!matched.length){results.append(el('li','Keine passenden Ausgaben. Versuch einen anderen Suchbegriff oder setz den Filter zurück.'));return;}
      for(const row of matched){
        const li=el('li');
        li.dataset.kind=row.kind;
        if(row.kind!=='daily'){
          const thumb=el('img');thumb.src='/assets/workbooks/'+row.slug+'.webp';thumb.alt='';thumb.width=46;thumb.height=65;thumb.loading='lazy';li.append(thumb);
        }
        li.append(el('h3',row.title),el('p',row.kind==='daily'?'PDF-Tagesausgabe':row.deck));
        if(row.kind!=='daily'){
          const a=el('a','Zum Porträt');a.href='/'+(['ki-benchmarks','ki-modelle','unternehmen'].includes(row.group)?row.group:'ki-plattformen')+'/'+row.platform+'/';li.append(a);
        }
        const b=el('button','PDF herunterladen');b.type='button';b.setAttribute('aria-label','PDF herunterladen: '+row.title);
        const status=el('small');status.setAttribute('role','status');
        bindFile(b,status,()=>file(row.kind==='daily'?'/archive-daily?date='+row.slug:'/download?slug='+row.slug,token,'IW-'+row.slug+'.pdf'));
        li.append(b,status);results.append(li);
      }
    };
    for(const f of [search,month,kind])f.addEventListener('input',update);
    update();section.hidden=false;return true;
  }
  async function wireSignup(wrap){
    const slug=wrap.dataset.wbSlug,status=wrap.querySelector('[role=status]'),form=wrap.querySelector('form');
    if(!slugOk(slug))return;
    for(const token of tokens()){
      try{
        if(slug==='archive'){if(await archive(token))return;continue;}
        const response=await req('/archive-status',{token});
        if(response.ok && (await response.json()).workbooks?.some(x=>x.slug===slug)){
          status.textContent='Dein bestätigter Zugang ist aktiv.';
          const b=el('button',(wrap.dataset.wbKind||'PDF')+' herunterladen');
          b.type='button';wrap.insertBefore(b,form);
          bindFile(b,status,()=>file('/download?slug='+slug,token,'IW-'+slug+'.pdf'));
          return;
        }
      }catch(_){}
    }
    try{
      const r=await req('/status?slug='+slug);
      if(!r.ok){status.textContent='Der PDF-Zugang ist noch nicht freigeschaltet.';return}
    }catch(_){status.textContent='Der PDF-Zugang ist gerade nicht erreichbar.';return}
    form.hidden=false;status.textContent='Fordere den Bestätigungslink für deinen PDF-Zugang an.';
    const submit=form.querySelector('button');
    form.addEventListener('submit',async(event)=>{
      event.preventDefault();
      if(!form.reportValidity())return;
      submit.disabled=true;
      const fields=new FormData(form);
      const body={email:String(fields.get('email')||'').trim(),consent:fields.has('consent'),website:String(fields.get('website')||'')};
      if(slug!=='archive')body.slug=slug;
      try{
        const r=await req(slug==='archive'?'/archive-request':'/request',{body});
        if(!r.ok)throw Error('Request');
        form.reset();form.hidden=true;status.textContent='Falls die Anfrage angenommen wurde, findest du den Bestätigungslink gleich im Postfach. Schau auch im Spam-Ordner nach.';
      }catch(_){status.textContent='Das hat gerade nicht geklappt. Versuch es später erneut.'}
      finally{submit.disabled=false}
    });
  }
  async function wireConfirmation(){
    const b=get('iw-wb-confirm'),save=get('iw-wb-save'),status=get('iw-wb-confirm-status');if(!b)return;
    const hash=new URLSearchParams(location.hash.slice(1)),token=hash.get('t'),slug=hash.get('slug');
    history.replaceState(null,'',location.pathname);
    if(!token||!slugOk(slug)||token.length>2048){status.textContent='Der Link ist unvollständig. Fordere einen neuen Bestätigungslink an.';return}
    status.textContent='Mit einem Klick bestätigst du deine E-Mail-Adresse und öffnest den PDF-Zugang.';
    b.hidden=false;
    b.addEventListener('click',async()=>{
      b.disabled=true;
      const isArchive=slug==='archive';
      try{
        const r=await req(isArchive?'/archive-confirm':'/confirm',{body:isArchive?{token}:{slug,token}});
        if(!r.ok)throw Error('Confirmation');
        const result=await r.json();
        if(!result.ok)throw Error('Confirmation');
        if(isArchive){
          if(!result.archiveToken||!await archive(result.archiveToken))throw Error('Archive');
          keepForTab(result.archiveToken);status.textContent='Dein Zugang ist bestätigt. Du kannst die Sammlung in diesem Tab nutzen.';
          get('iw-wb-search').focus();
        }else{
          if(!result.downloadToken)throw Error('Workbook');
          status.textContent='Dein PDF ist bereit.';
          bindFile(save,status,()=>file('/download?slug='+slug,result.downloadToken,'IW-Workbook-'+slug+'.pdf'));save.hidden=false;save.focus();
        }
        b.hidden=true;
      }catch(_){status.textContent='Der Link konnte nicht bestätigt werden. Er ist möglicherweise abgelaufen. Fordere bei Bedarf einen neuen Link an.'}
      finally{b.disabled=false}
    });
  }
  for(const w of document.querySelectorAll('.iw-wb-sign'))wireSignup(w);
  wireConfirmation();
})();
