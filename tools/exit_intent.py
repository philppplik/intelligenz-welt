#!/usr/bin/env python3
"""Exit-hint dialog promoting the free daily PDF edition (Tagesausgabe).

No tracking, no cookies, no data collection: the only storage is a
sessionStorage flag so the dialog appears at most once per browser session
(disclosed in Datenschutz and Cookies & Einstellungen). Desktop trigger:
mouse leaves the window toward the top. Mobile has no real exit intent, so
the honest fallback is a fast scroll-up after reading deep into the page
(address-bar gesture). Never fires in the first seconds, never while the
burger menu, the consent panel or another modal is open, and closes via X,
Escape or backdrop tap.

Final idempotent static postprocessor, like footer.py. Usage:
    exit_intent.py OUT
"""
import pathlib, sys

ARM_MS = 8000
STORAGE_KEY = "iw-exit-report"
REPORT_PDF = "/tagesbericht-anmelden/"
REPORT_PAGE = "/berichte/"
# Lead-Wall pages: the dialog would advertise the report on its own signup flow.
NO_DIALOG = ("/tagesbericht-anmelden/", "/tagesbericht-bestaetigt/", "/abmelden/", "/archiv/", "/workbook-bestaetigen/")

SNIPPET = """<style>
.iw-exit{position:fixed;inset:0;z-index:80;display:flex;align-items:flex-end;justify-content:center;box-sizing:border-box;padding:12px;padding-bottom:max(12px,env(safe-area-inset-bottom));background:#0b15298c}
.iw-exit[hidden]{display:none}
html[data-iw-exit-open]{overflow:hidden}
.iw-exit .dlg{position:relative;display:grid;grid-template-columns:minmax(0,1fr);box-sizing:border-box;width:min(100%,760px);max-height:calc(100vh - 24px);max-height:calc(100dvh - 24px);overflow:auto;overscroll-behavior:contain;background:var(--bg,#fff);color:var(--fg,#101a2d);border-radius:20px;box-shadow:0 24px 75px #07112658}
.iw-exit .iw-exit-visual{position:relative;display:grid;place-items:center;min-height:145px;isolation:isolate;overflow:hidden;background:radial-gradient(ellipse at 68% 32%,#245bbd 0%,#123c86 49%,#102750 100%)}
.iw-exit .iw-exit-visual:before{content:"";position:absolute;inset:0;background:radial-gradient(circle,#d2e8ff70 1px,transparent 1.4px) 0 0/14px 14px;opacity:.34;mask-image:linear-gradient(120deg,#000 5%,transparent 84%)}
.iw-exit .iw-exit-visual:after{content:"";position:absolute;width:74%;aspect-ratio:1;border:1px solid #d5e6ff3d;border-radius:50%;box-shadow:0 0 0 17px #e3f0ff14,0 0 0 35px #e3f0ff0c;transform:translate(5%,-3%);z-index:-1}
.iw-exit .stack{position:relative;width:min(78%,272px);height:132px}
.iw-exit .sheet{position:absolute;display:block;width:75px;aspect-ratio:210/297;background:#f8fbff;color:#123368;border:1px solid #fff9;border-radius:4px;box-shadow:0 8px 18px #0115347a;overflow:hidden;font-family:inherit}
.iw-exit .sheet-a{left:28%;top:10%;transform:rotate(-12deg)}
.iw-exit .sheet-b{left:49%;top:12%;transform:rotate(12deg);opacity:.94}
.iw-exit .sheet img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.iw-exit .sheet-fallback{display:block;font-weight:800;font-size:8px;line-height:1.2;padding:8% 7%;text-align:left}
.iw-exit .sheet-fallback:after{content:"";display:block;width:100%;height:34px;margin-top:8px;background:linear-gradient(150deg,#143d89,#98bbf4);border-radius:2px;box-shadow:0 41px 0 -12px #b7cdea}
.iw-exit .pdf{position:absolute;bottom:15%;right:15%;display:inline-flex;align-items:center;gap:4px;border:1px solid #fff7;border-radius:8px;padding:5px 8px;color:#14366d;background:#eef5ff;box-shadow:0 5px 15px #091c4d69;transform:rotate(6deg);font-size:11px;font-weight:800}
.iw-exit .pdf svg{width:13px;height:13px}
.iw-exit .copy{padding:18px 20px 14px}
.iw-exit h2{margin:0 0 7px;font-size:clamp(23px,4.2vw,34px);line-height:1.07;letter-spacing:-.04em;color:inherit;text-wrap:balance}
.iw-exit .txt{margin:0 0 13px;font-size:14px;color:var(--mut,#46566e);line-height:1.44}
.iw-exit .row{display:flex;flex-direction:column;gap:5px}
.iw-exit a.go,.iw-exit a.arc{box-sizing:border-box;display:flex;align-items:center;justify-content:center;gap:8px;min-height:44px;padding:8px 12px;border-radius:9px;font-weight:700;font-size:14px;text-decoration:none;text-align:center;line-height:1.25}
.iw-exit a.go{background:#1451ac;color:#fff}
.iw-exit a.go:hover{background:#16468d;color:#fff}
.iw-exit a.go svg{width:16px;height:16px;flex:none}
.iw-exit a.arc{color:inherit;min-height:40px}
.iw-exit a.arc:hover{text-decoration:underline;text-underline-offset:3px}
.iw-exit .x{position:absolute;z-index:2;top:8px;right:8px;min-width:44px;min-height:44px;border:0;background:#fff;color:#203355;border-radius:100%;cursor:pointer;display:grid;place-items:center;box-shadow:0 1px 5px #07112625}
.iw-exit .x svg{width:19px;height:19px;pointer-events:none}
.iw-exit .x:hover{background:#eef4fc}
.iw-exit .fine{margin:9px 0 0;color:var(--mut,#53637a);font-size:12px;line-height:1.35;text-align:center}
.iw-exit .no{display:block;margin:4px auto 0;background:none;border:0;color:inherit;font:inherit;font-size:13px;cursor:pointer;min-height:36px;padding:4px 8px;text-decoration:underline;text-underline-offset:3px}
.iw-exit :focus-visible{outline:2px solid #2c70d1;outline-offset:3px}
@media(min-width:660px){.iw-exit{align-items:center}.iw-exit .dlg{grid-template-columns: minmax(0,.85fr) minmax(0,1fr)}.iw-exit .copy{padding:47px 30px 21px}.iw-exit .iw-exit-visual{min-height:100%}.iw-exit .stack{height:240px}.iw-exit .sheet{width:125px}.iw-exit .sheet-a{left:16%;top:9%}.iw-exit .sheet-b{left:40%;top:14%}.iw-exit .pdf{bottom:13%;right:9%;font-size:13px;padding:7px 10px}.iw-exit .pdf svg{width:16px;height:16px}.iw-exit .no{margin-top:8px}}
@media(max-height:590px) and (max-width:659px){.iw-exit .iw-exit-visual{min-height:105px}.iw-exit .stack{transform:scale(.75);height:105px}.iw-exit .copy{padding-top:13px}}
@media(prefers-reduced-motion:no-preference){.iw-exit .dlg{animation:iwex .22s ease}@keyframes iwex{from{transform:translateY(10px);opacity:0}}}
</style>
<div class="iw-exit" id="iw-exit" hidden>
<div class="dlg" role="dialog" aria-modal="true" aria-labelledby="iw-exit-t" aria-describedby="iw-exit-txt iw-exit-fine">
<button type="button" class="x" data-x aria-label="Hinweis schließen"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="m6 6 12 12M18 6 6 18"/></svg></button>
<div class="iw-exit-visual" aria-hidden="true"><div class="stack">
<span class="sheet sheet-b"><span class="sheet-fallback">Intelligenz Welt<br>KI-Pulse</span><img hidden data-report-src="/assets/report-preview/breaker-thumb2.jpg" width="297" height="420" alt="" decoding="async"></span>
<span class="sheet sheet-a"><span class="sheet-fallback">Intelligenz Welt<br>Tagesausgabe</span><img hidden data-report-src="/assets/report-preview/breaker-thumb.jpg" width="297" height="420" alt="" decoding="async"></span>
<span class="pdf"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M7 3h7l4 4v14H7zM14 3v5h4M10 12h5m-5 4h5"/></svg>PDF-Vorschau</span></div></div>
<div class="copy">
<h2 id="iw-exit-t">Die KI-News des Tages zum Mitnehmen</h2>
<p class="txt" id="iw-exit-txt">Aktuelle Schlagzeilen und die neuesten Artikel von Intelligenz Welt, gesammelt in einem PDF mit Quellen zum Weiterlesen.</p>
<div class="row"><a class="go" href="__PDF__">Gratis-Tagesausgabe holen <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14m-6-6 6 6-6 6"/></svg></a><a class="arc" href="__PAGE__">Ausgabe erst ansehen</a></div>
<p class="fine" id="iw-exit-fine">E-Mail bestätigen, dann herunterladen. Kein Newsletter.</p>
<button type="button" class="no" data-x>Nein, danke</button>
</div>
</div>
</div>
<script>(function(){
var el=document.getElementById("iw-exit");if(!el)return;
var ARM=__ARM__,armed=false,shown=false,lastFocus=null;
try{if(sessionStorage.getItem("__KEY__"))shown=true}catch(e){}
setTimeout(function(){armed=true},ARM);
function blocked(){if(shown||!armed||!el.hidden)return true;
var mn=document.getElementById("menu");if(mn&&mn.classList.contains("open"))return true;
var cs=document.getElementById("iw-consent");if(cs&&!cs.hidden)return true;
return Array.from(document.querySelectorAll("dialog[open],[aria-modal=true]")).some(function(d){
return !el.contains(d)&&d.getClientRects().length>0&&getComputedStyle(d).visibility!=="hidden"})}
function show(){if(blocked())return;shown=true;try{sessionStorage.setItem("__KEY__","1")}catch(e){}
lastFocus=document.activeElement;el.hidden=false;document.documentElement.setAttribute("data-iw-exit-open","");
el.querySelectorAll("[data-report-src]").forEach(function(img){
img.addEventListener("load",function(){img.hidden=false},{once:true});img.src=img.getAttribute("data-report-src")});
var b=el.querySelector(".x");if(b)b.focus({preventScroll:true})}
function hide(){if(el.hidden)return;el.hidden=true;document.documentElement.removeAttribute("data-iw-exit-open");
if(lastFocus&&lastFocus.focus)lastFocus.focus({preventScroll:true})}
document.addEventListener("mouseout",function(e){if(!e.relatedTarget&&e.clientY<=8)show()});
if(window.matchMedia&&matchMedia("(pointer:coarse)").matches){
var deep=0,lastY=window.scrollY,lastT=0;
addEventListener("scroll",function(){var y=window.scrollY,t=Date.now();
if(y>deep)deep=y;
if(deep>=500&&lastY-y>140&&t-lastT<300&&y<deep-300)show();
lastY=y;lastT=t},{passive:true})}
el.addEventListener("click",function(e){if(e.target===el||e.target.closest("[data-x]"))hide()});
document.addEventListener("keydown",function(e){if(el.hidden)return;
if(e.key==="Escape"){e.preventDefault();hide();return}
if(e.key!=="Tab")return;
var f=el.querySelectorAll("a[href],button"),first=f[0],last=f[f.length-1];
if(e.shiftKey&&(document.activeElement===first||!el.contains(document.activeElement))){e.preventDefault();last.focus()}
else if(!e.shiftKey&&(document.activeElement===last||!el.contains(document.activeElement))){e.preventDefault();first.focus()}});
})()</script>""".replace('__ARM__', str(ARM_MS)).replace('__KEY__', STORAGE_KEY).replace('__PDF__', REPORT_PDF).replace('__PAGE__', REPORT_PAGE)

MARKER = 'id="iw-exit"'


def attach(html, path):
    """Inject the dialog before </body> on every page except the reports page itself."""
    if path.rstrip('/') in {'/embed-rss-feed/de', '/embed-rss-feed/en'}:
        return html  # Standalone feed widgets must have no dialog or scripts.
    if path.startswith('/entdecken/'):  # Standalone German house-ad landing pages.
        return html
    if path.startswith('/en/'):  # English pilot: the dialog is German-only
        return html
    if path.rstrip('/') in {p.rstrip('/') for p in (REPORT_PAGE, *NO_DIALOG)} or MARKER in html or '</body>' not in html:
        return html
    return html.replace('</body>', SNIPPET + '</body>', 1)


def main(out):
    out = pathlib.Path(out)
    n = 0
    for f in sorted(out.rglob('*.html')):
        rel = '/' + f.relative_to(out).as_posix()
        path = rel[:-len('index.html')] if rel.endswith('index.html') else rel
        t = f.read_text(encoding='utf-8')
        # Meta-refresh stubs (removed areas) redirect instantly; no dialog there.
        if 'http-equiv="refresh"' in t:
            continue
        new = attach(t, path)
        if new != t:
            f.write_text(new, encoding='utf-8'); n += 1
    print('IW exit hint: %d pages' % n)


if __name__ == '__main__':
    main(sys.argv[1])
