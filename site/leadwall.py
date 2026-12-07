"""Lead-Wall-Seiten fuer die Intelligenz-Welt-Tagesausgabe (DOI -> PDF-Gate).
Seiten: /tagesbericht-anmelden/, /tagesbericht-bestaetigt/, /abmelden/ (alle noindex).
JS: out/assets/leadwall.js (Formular-POST ans dhn-Backend, Token nur nach aktivem Klick im localStorage).
Aufruf aus build.py: from leadwall import build_leadwall; build_leadwall(page, OUT, BASE)"""

CONSENT = ('Ja, ich melde mich für den kostenlosen PDF-Zugang zur täglichen Tagesausgabe von Intelligenz Welt an. '
 'Nach der Bestätigung meiner E-Mail-Adresse (Double-Opt-In) kann ich die aktuelle Ausgabe als PDF laden. '
 'Ich kann meine Einwilligung jederzeit mit Wirkung für die Zukunft widerrufen, '
 'z. B. per E-Mail an <a href="mailto:philipp.l.paulik@gmail.com">philipp.l.paulik@gmail.com</a>. '
 'Der Versand der E-Mails erfolgt über den Dienstleister Resend (PLUS FIVE FIVE, Inc., USA); eine Übermittlung in die USA kann dabei stattfinden; '
 'Details in der <a href="/datenschutz/#tagesbericht-anmeldung">Datenschutzerklärung</a>.')

CONSENT_NL = ('Ja, ich möchte zusätzlich den Wochenrückblick von Intelligenz Welt erhalten (sonntags per E-Mail). '
 'Diese Einwilligung ist freiwillig und unabhängig vom PDF-Zugang; ich kann sie jederzeit gesondert widerrufen, '
 'z. B. über den Abmeldelink in jeder Wochenrückblick-Mail oder per E-Mail an <a href="mailto:philipp.l.paulik@gmail.com">philipp.l.paulik@gmail.com</a>.')

CSS = ('<style>.lw{max-width:560px}.lw label{display:block;font-weight:600;margin:18px 0 6px}.lw input[type=email]{box-sizing:border-box;width:100%;min-height:46px;'
 'padding:10px 12px;font:inherit;border:1px solid var(--line,#cbd5e1);border-radius:8px;background:var(--bg,#fff);color:var(--fg,#0f172a)}'
 '.lw .lw-c{display:flex;gap:10px;align-items:flex-start;margin:16px 0;font-size:14px;line-height:1.55;font-weight:400}'
 '.lw .lw-c input{margin:3px 0 0;padding:0;min-height:20px;width:20px;height:20px;flex:none;accent-color:#1d6bc0}'
 '.lw button.lw-go,.lw a.lw-go{display:inline-flex;align-items:center;justify-content:center;min-height:46px;padding:12px 20px;border:0;border-radius:8px;'
 'background:#1d6bc0;color:#fff;font:600 15px system-ui,sans-serif;cursor:pointer;text-decoration:none}'
 '.lw button:disabled{opacity:.6}.lw .lw-hp{position:absolute;left:-9999px;height:0;overflow:hidden}'
 '.lw .lw-msg{margin-top:16px;padding:12px 14px;border:1px solid var(--line,#cbd5e1);border-radius:8px}.lw .lw-err{border-color:#c0392b}'
 '.lw small{display:block;margin-top:14px;color:var(--mut,#64748b)}</style>')

FORM = ('<form class="lw" id="lw-form" data-ep="iwsub" method="post" novalidate><label for="lw-email">E-Mail-Adresse</label>'
 '<input id="lw-email" name="email" type="email" autocomplete="email" inputmode="email" required>'
 '<div class="lw-hp" aria-hidden="true"><label>Nicht ausfüllen<input name="website" tabindex="-1" autocomplete="off"></label></div>'
 '<label class="lw-c" for="lw-consent"><input id="lw-consent" name="consent" type="checkbox" required><span>' + CONSENT + '</span></label>'
 '<label class="lw-c" for="lw-nl"><input id="lw-nl" name="nl" type="checkbox"><span>' + CONSENT_NL + '</span></label>'
 '<button class="lw-go" type="submit">Kostenlos anmelden</button><div class="lw-msg" id="lw-msg" role="status" hidden></div>'
 '<small>Nur die E-Mail-Adresse ist Pflicht. Kein Kauf, kein Preis. Keine Tracking-Pixel in unseren E-Mails. '
 'Anmeldezeitpunkt, Bestätigungszeitpunkt, Textversion und IP-Adresse werden als Einwilligungsnachweis gespeichert.</small></form>')

PAGES = {
 'tagesbericht-anmelden': ('Tagesausgabe gratis erhalten', 'Anmeldung zur kostenlosen Intelligenz-Welt-Tagesausgabe als PDF. Double-Opt-In, jederzeit abbestellbar.',
  '<div class="w"><article class="art"><h1>Tagesausgabe gratis erhalten</h1>'
  '<p>Neu hier? Bestätige deine E-Mail-Adresse einmal, um die aktuelle Tagesausgabe als PDF zu laden. Schon angemeldet? Fordere unten einen neuen Zugangslink an.</p>'
  + FORM + '</article></div>'),
 'tagesbericht-bestaetigt': ('Anmeldung bestätigt', 'Bestätigung der Anmeldung zur Intelligenz-Welt-Tagesausgabe.',
  '<div class="w"><article class="art"><h1 id="lw-h">Anmeldung bestätigt</h1><div class="lw" id="lw-ok" hidden>'
  '<p>Danke. Du bist angemeldet. Hier ist die aktuelle Tagesausgabe:</p><p><a class="lw-go" id="lw-dl" href="/tagesbericht-anmelden/">PDF herunterladen</a></p>'
  '<p><button class="lw-go" type="button" id="lw-keep">PDF herunterladen und auf diesem Gerät eingetragen bleiben</button></p>'
  '<small>Mit „eingetragen bleiben“ speichern wir auf diesem Gerät einen Eintrag (Anmeldestatus, 12 Monate), damit du die Anmeldung nicht erneut eintippen musst. '
  'Löschbar über die Browserdaten.</small></div>'
  '<div class="lw" id="lw-bad" hidden><p>Der Bestätigungslink ist abgelaufen oder ungültig. <a href="/tagesbericht-anmelden/">Bitte melde dich erneut an.</a></p></div></article></div>'),
 'abmelden': ('Abgemeldet', 'Abmeldung von der Intelligenz-Welt-Tagesausgabe.',
  '<div class="w"><article class="art"><h1>Abmeldung</h1><div class="lw">'
  '<p id="lw-u">Du bist abgemeldet. Deine Anmeldung ist deaktiviert und der PDF-Zugang gesperrt. Auf Wunsch löschen wir deine gespeicherten Daten (E-Mail an <a href="mailto:philipp.l.paulik@gmail.com">philipp.l.paulik@gmail.com</a>); der Einwilligungsnachweis bleibt getrennt gespeichert.</p></div></article></div>')}

JS = r'''(function(){
  // Backend-Basis optional per <meta name="iw-lw-api" content="https://..."> oder window.IW_LW_API ueberschreiben.
  var m=document.querySelector('meta[name="iw-lw-api"]'),API=(window.IW_LW_API||(m&&m.content)||'https://daily-hob-newsletter.vercel.app/lw').replace(/\/$/,'');
  var KEY='iw-lw-k',DAYS=365;
  function get(){try{var r=JSON.parse(localStorage.getItem(KEY)||'null');if(r&&r.exp>Date.now())return r.k}catch(e){}return null}
  function set(k){try{localStorage.setItem(KEY,JSON.stringify({k:k,exp:Date.now()+DAYS*864e5}))}catch(e){}}
  var path=location.pathname.replace(/\/$/,'');
  var query=new URLSearchParams(location.search);
  function checkedDate(d){
    if(!d||!/^\d{4}-\d{2}-\d{2}$/.test(d))return '';
    var day=new Date(d+'T00:00:00Z');return !isNaN(day.getTime())&&day.toISOString().slice(0,10)===d?d:'';
  }
  var wanted=checkedDate(query.get('d')), invalidDate=query.has('d')&&!wanted;
  function pdf(k,d){return API+'/api/iwpdf?k='+encodeURIComponent(k)+(d?'&d='+d:'');}
  function markDate(el,d){
    if(!d)return;
    var notice=document.createElement('p');notice.textContent='Gewählte Ausgabe: '+d.split('-').reverse().join('.');
    el.prepend(notice);
  }
  function showUnavailable(form){
    var box=document.createElement('p');box.setAttribute('role','status');
    box.textContent=wanted?'Diese Ausgabe ist gerade nicht verfügbar. ':'Diese PDF-Ausgabe ist gerade nicht verfügbar. ';
    var a=document.createElement('a');a.href='/berichte/#archiv';a.textContent='Andere Ausgabe wählen';
    box.append(a);form.insertAdjacentElement('beforebegin',box);form.hidden=true;
  }

  // 1) Report-Links: eingetragene Abonnenten gehen direkt zum PDF, alle anderen zur Anmeldung.
  document.querySelectorAll('a[href="/tagesbericht-anmelden/"]:not(.lw-go),a[href^="/tagesbericht-anmelden/?d="]').forEach(function(a){
    var k=get(), url=new URL(a.href,location.href), day=checkedDate(url.searchParams.get('d'));
    if(k&&API&&(!url.searchParams.has('d')||day))a.href=pdf(k,day);
  });
  // 2) Anmeldeformular
  var f=document.getElementById('lw-form');
  var daily=!!f&&(f.getAttribute('data-ep')||'iwsub')==='iwsub';
  if(daily&&(invalidDate||query.get('e')==='nopdf')){showUnavailable(f);return;}
  if(daily){
    markDate(f,wanted);
    var known=get(), first=f.querySelector('label');
    if(known&&API){
      var a=document.createElement('a');a.className='lw-go';a.href=pdf(known,wanted);a.textContent=wanted?'Gewählte Ausgabe herunterladen':'Aktuelle Ausgabe herunterladen';
      var row=document.createElement('p');row.appendChild(a);f.insertBefore(row,first);
    }
    var restore=document.createElement('button');restore.type='submit';restore.id='lw-restore';restore.className='lw-go';restore.textContent='Schon angemeldet? Zugangslink anfordern';
    var restoreRow=document.createElement('p');restoreRow.appendChild(restore);f.insertBefore(restoreRow,document.getElementById('lw-msg'));
  }
  if(f)f.addEventListener('submit',function(e){e.preventDefault();var msg=document.getElementById('lw-msg'),b=f.querySelector('button[type=submit]:not(#lw-restore)'),recover=daily&&e.submitter===restore;
    if(b.disabled)return;
    function busy(value){b.disabled=value;if(restore)restore.disabled=value;}
    function show(t,err){msg.hidden=false;msg.className='lw-msg'+(err?' lw-err':'');msg.textContent=t}
    var em=f.email.value.trim();
    if(!/^\S+@\S+\.\S{2,}$/.test(em))return show('Bitte gib eine gültige E-Mail-Adresse ein.',1);
    if(!recover&&!f.consent.checked)return show('Bitte stimme der Anmeldung zur Tagesausgabe zu (Checkbox).',1);
    if(!API)return show('Die Anmeldung ist noch nicht freigeschaltet.',1);
    busy(true);
    fetch(API+'/api/'+(f.getAttribute('data-ep')||'iwsub'),{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify(recover?{email:em,restore:true,website:f.website.value,d:wanted||undefined}:{email:em,consent:true,nl:!!(f.nl&&f.nl.checked),website:f.website.value,d:daily?(wanted||undefined):undefined})})
      .then(function(r){return r.json()}).then(function(j){busy(false);
        if(j.ok)show('Prüfe dein E-Mail-Postfach und den Spam-Ordner. Wenn ein neuer Link erforderlich ist, bekommst du ihn per E-Mail.');
        else show('Das hat nicht geklappt. Bitte prüfe die Eingaben.',1)})
      .catch(function(){busy(false);show('Verbindungsfehler. Bitte versuche es später erneut.',1)});
  });
  // 3) Bestaetigungsseite: Token kommt im URL-Fragment; nur ein aktiver Klick speichert ihn (Option B).
  if(path==='/tagesbericht-bestaetigt'){
    var params=new URLSearchParams(location.search);
    if(params.get('restore')==='1'){
      var m=/^#r=([A-Za-z0-9._~-]+)$/.exec(location.hash), heading=document.getElementById('lw-h');
      var ok=document.getElementById('lw-ok'),bad=document.getElementById('lw-bad');
      history.replaceState(null,'',location.pathname);
      heading.textContent='Zugang zur Tagesausgabe';
      var dateLabel;
      if(wanted){dateLabel=document.createElement('div');heading.insertAdjacentElement('afterend',dateLabel);markDate(dateLabel,wanted);}
      if(!m||!API){bad.hidden=false;return;}
      var ctl=document.createElement('button');ctl.type='button';ctl.className='lw-go';ctl.textContent='PDF-Zugang öffnen';
      heading.insertAdjacentElement('afterend',ctl);
      ctl.addEventListener('click',function(){
        ctl.disabled=true;
        fetch(API+'/api/confirm?s=restore-iw',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({token:m[1]})})
          .then(function(r){if(!r.ok)throw Error('expired');return r.json();})
          .then(function(j){
            if(!j.ok||typeof j.k!=='string'||!j.k)throw Error('invalid');
            var selected=checkedDate(j.d)||wanted;
            var dl=document.getElementById('lw-dl');dl.href=pdf(j.k,selected);
            ok.querySelector('p').textContent=selected?'Hier ist deine gewählte Tagesausgabe.':'Hier ist die aktuelle Tagesausgabe.';
            document.getElementById('lw-keep').addEventListener('click',function(){set(j.k);location.href=dl.href;});
            if(dateLabel)dateLabel.remove();
            markDate(ok,selected);ctl.remove();ok.hidden=false;dl.focus();
          }).catch(function(){ctl.remove();bad.hidden=false;});
      });
      return;
    }
    var fragment=new URLSearchParams(location.hash.slice(1)), key=fragment.get('k'), day=checkedDate(fragment.get('d')), ok=document.getElementById('lw-ok'),bad=document.getElementById('lw-bad');
    if(key&&API&&(!fragment.has('d')||day)){var k=key;history.replaceState(null,'',location.pathname);ok.hidden=false;
      var dl=document.getElementById('lw-dl');dl.href=pdf(k,day);
      if(day){ok.querySelector('p').textContent='Hier ist deine gewählte Tagesausgabe.';markDate(ok,day);}
      document.getElementById('lw-keep').addEventListener('click',function(){set(k);location.href=dl.href});
    }else bad.hidden=false;
  }
})();'''

def build_leadwall(page, OUT, BASE):
    import os, re
    for slug, (title, desc, body) in PAGES.items():
        page('/%s/' % slug, '%s | Intelligenz Welt' % title, desc, CSS + body)
        p = os.path.join(OUT, slug, 'index.html')
        h = open(p, encoding='utf-8').read()
        h = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex,follow">', h, count=1)
        h = h.replace('</body>', '<script src="/assets/leadwall.js?v=20261207-archive" defer></script></body>', 1)
        open(p, 'w', encoding='utf-8').write(h)
    os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True)
    open(os.path.join(OUT, 'assets', 'leadwall.js'), 'w', encoding='utf-8').write(JS)
    print('leadwall pages:', ', '.join(PAGES))
