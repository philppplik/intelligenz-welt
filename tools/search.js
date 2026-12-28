(function(){
var inp=document.getElementById('sq'),list=document.getElementById('sresults'),stat=document.getElementById('sstatus'),chipbox=document.getElementById('schips');
if(!inp||!list)return;
var docs=[],vocab=[],labels={},order=[],active='alle',LIMIT=60,wantType='';
function norm(s){return (s||'').toLowerCase().replace(/ä/g,'ae').replace(/ö/g,'oe').replace(/ü/g,'ue').replace(/ß/g,'ss').normalize('NFD').replace(/[\u0300-\u036f]/g,'')}
function compact(s){return norm(s).replace(/[^a-z0-9]+/g,'')}
function lev1(a,b){var la=a.length,lb=b.length;if(Math.abs(la-lb)>1)return false;var i=0,j=0,d=0;while(i<la&&j<lb){if(a[i]===b[j]){i++;j++}else{d++;if(d>1)return false;if(la>lb)i++;else if(lb>la)j++;else{i++;j++}}}if(i<la||j<lb)d++;return d<=1}
function typo(t,w){if(lev1(t,w))return true;if(w.length>t.length+1)return lev1(t,w.slice(0,t.length))||lev1(t,w.slice(0,t.length+1));return false}
function esc(s){var d=document.createElement('div');d.textContent=s;return d.innerHTML}
function label(ty){return labels[ty]||'Seite'}
function prep(payload){
var types=payload.types||[];
types.forEach(function(t){labels[t.id]=t.label;order.push(t.id)});
if(!order.length)order=['alle','artikel','news','modell','unternehmen','tool','wissen','seite'];
if(wantType&&labels[wantType])active=wantType;
docs=(payload.docs||[]).map(function(o){var ti=norm(o.t),tg=norm((o.k||'')+' '+(o.g||'')),bo=norm((o.d||'')+' '+(o.x||''));
return{o:o,ty:o.ty||'seite',ti:ti,tg:tg,bo:bo,tc:ti.replace(/[^a-z0-9]+/g,''),bc:(tg+' '+bo).replace(/[^a-z0-9]+/g,'')}});
var seen={},v=[];docs.forEach(function(e){(e.ti+' '+e.tg+' '+e.bo).split(/[^a-z0-9]+/).forEach(function(w){if(w.length>3&&!seen[w]){seen[w]=1;v.push(w)}})});vocab=v;
chips();
}
function counts(){var c={alle:docs.length};docs.forEach(function(e){c[e.ty]=(c[e.ty]||0)+1});return c}
function chips(c){
if(!chipbox)return;
c=c||counts();
var html='';
order.forEach(function(id){if(id!=='alle'&&!c[id])return;
html+='<button type="button" class="schip" data-ty="'+esc(id)+'" aria-pressed="'+(id===active?'true':'false')+'">'+esc(label(id))+'<span>'+c[id]+'</span></button>'});
chipbox.innerHTML=html;chipbox.hidden=false;
}
function corrections(t){var c=[t];if(t.length>3){for(var j=0;j<vocab.length;j++){var w=vocab[j];if(w!==t&&typo(t,w)){c.push(w);if(c.length>25)break}}}return c}
function card(o){
var meta=[],ico='';
if(o.lg)ico='<span class="sico"><span class="sini" aria-hidden="true">'+esc(o.ini||'')+'</span><img src="/assets/portrait-logos/'+esc(o.lg)+'" alt="" width="44" height="44" loading="lazy" decoding="async" onerror="this.remove()"></span>';
else if(o.ini)ico='<span class="sico mono" aria-hidden="true">'+esc(o.ini)+'</span>';
if(o.co)meta.push(esc(o.co));
if(o.dt)meta.push(esc(o.dt));
if(o.ext)meta.push('externe Quelle');
return '<li><a class="scard" href="'+esc(o.u)+'"'+(o.ext?' target="_blank" rel="noopener"':'')+'>'+ico+'<span class="sbody"><span class="sbadge b-'+esc(o.ty)+'">'+esc(label(o.ty))+'</span><strong class="stt">'+esc(o.t)+(o.ext?' \u2197':'')+'</strong>'+(o.d?'<span class="sd">'+esc(o.d)+'</span>':'')+(meta.length?'<span class="sm">'+meta.join(' \u00b7 ')+'</span>':'')+'</span></a></li>';
}
function run(){
var q=inp.value.trim();list.innerHTML='';
if(q.length<2){stat.innerHTML='';chips();return}
var tokens=norm(q).split(/[^a-z0-9]+/).filter(function(t){return t.length>1});
if(!tokens.length){stat.innerHTML='';chips();return}
var corr=tokens.map(corrections),nq=compact(q),res=[];
docs.forEach(function(e){var score=0,ok=true;
for(var i=0;i<corr.length;i++){var s=0;
for(var k=0;k<corr[i].length;k++){var t=corr[i][k],f=k===0?1:0.34,tc=compact(t);
if(e.ti.indexOf(t)>=0)s=Math.max(s,10*f);else if(e.tg.indexOf(t)>=0)s=Math.max(s,6*f);else if(e.bo.indexOf(t)>=0)s=Math.max(s,3*f);
else if(tc.length>1&&e.tc.indexOf(tc)>=0)s=Math.max(s,4*f);else if(tc.length>1&&e.bc.indexOf(tc)>=0)s=Math.max(s,2*f)}
if(s<0.5){ok=false;break}score+=s}
if(!ok)return;
if(nq.length>2&&e.tc===nq)score+=8;else if(nq.length>2&&e.tc.indexOf(nq)===0)score+=3;
if(e.o.ext)score*=0.8;  /* own pages first, aggregated KI-Pulse headlines after them */
res.push([score,e])});
res.sort(function(a,b){return b[0]-a[0]||((b[1].o.ts||0)-(a[1].o.ts||0))});
var all=res.length,shown=active==='alle'?res:res.filter(function(r){return r[1].ty===active});
var per={alle:all};res.forEach(function(r){per[r[1].ty]=(per[r[1].ty]||0)+1});chips(per);
var msg;
if(!all){msg='Keine Treffer f\u00fcr \u201e'+esc(q)+'\u201c. Tipp: Umlaute und kleine Tippfehler werden verziehen.'}
else if(!shown.length){msg='Keine Treffer f\u00fcr \u201e'+esc(q)+'\u201c in '+esc(label(active))+'. '+all+' Treffer in anderen Bereichen. <button type="button" class="slink" data-reset="1">Alle Bereiche durchsuchen</button>'}
else if(active==='alle'){msg=shown.length+(shown.length===1?' Treffer':' Treffer')+(shown.length>LIMIT?' \u00b7 die ersten '+LIMIT:'')}
else{msg=shown.length+(shown.length===1?' Treffer':' Treffer')+' in '+esc(label(active))+' \u00b7 '+all+' insgesamt'+(shown.length>LIMIT?' \u00b7 die ersten '+LIMIT:'')}
stat.innerHTML=msg;
list.innerHTML=shown.slice(0,LIMIT).map(function(r){return card(r[1].o)}).join('');
try{if(history.replaceState){var p='?q='+encodeURIComponent(q)+(active==='alle'?'':'&ty='+encodeURIComponent(active));history.replaceState(null,'',p)}}catch(e){}
}
var tm;inp.addEventListener('input',function(){clearTimeout(tm);tm=setTimeout(run,120)});
var f=inp.closest('form');if(f)f.addEventListener('submit',function(e){e.preventDefault();run()});
if(chipbox)chipbox.addEventListener('click',function(e){var b=e.target.closest('.schip');if(!b)return;active=b.getAttribute('data-ty')||'alle';chips();run()});
stat.addEventListener('click',function(e){if(!e.target.closest('[data-reset]'))return;active='alle';chips();run()});
try{var ps=new URLSearchParams(location.search);var mq=ps.get('q');if(mq)inp.value=mq;var mt=ps.get('ty');if(mt)wantType=mt}catch(e){}
fetch('/search-index.json').then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){prep(j.docs?j:{docs:j});run()}).catch(function(){stat.textContent='Der Suchindex konnte nicht geladen werden.'});
})();
