/* Advisory memory bands. No device inspection, storage, or requests. */
(function (root) {
  'use strict';
  const list = [
    {name:'Qwen3 4B', tag:'qwen3:4b', gb:2.5, fmt:'Q4_K_M'},
    {name:'Gemma 3 4B', tag:'gemma3:4b', gb:3.4, fmt:'Q4_K_M'},
    {name:'Qwen3.5 9B', tag:'qwen3.5:9b-q4_K_M', gb:6.6, fmt:'Q4_K_M'},
    {name:'Gemma 3 12B', tag:'gemma3:12b', gb:8.2, fmt:'Q4_K_M'},
    {name:'GPT-OSS 20B', tag:'gpt-oss:20b', gb:14, fmt:'MXFP4'},
  ];
  function estimate(pkgGB, context, budget) {
    if (!(pkgGB > 0) || !(budget > 0) || ![2048,4096,8192,16384].includes(context)) return null;
    const weights = pkgGB * 1e9 / 2 ** 30;
    // Fixed, deliberately broad planning allowance, not architecture-specific KV sizing.
    const low = Math.ceil((weights + 0.75 + context / 4096 * 0.25) * 2) / 2;
    const high = Math.ceil((weights * 1.15 + 1.25 + context / 4096 * 0.75) * 2) / 2;
    return {low, high, status: budget >= high ? 'Puffer vorhanden' : budget >= low ? 'Knapp, testen' : 'Eher zu wenig Speicher'};
  }
  if (typeof module !== 'undefined') module.exports = {estimate,list};
  if (!root.document) return;
  const form = root.document.querySelector('#local-fit');
  if (!form) return;
  const mode = form.elements.mode, memory = form.elements.memory, context = form.elements.context;
  const results = root.document.querySelector('#local-fit-results');
  const guidance = root.document.querySelector('#local-fit-guidance');
  const modeHelp = {
    shared:'Freier gemeinsam genutzter Speicher, z. B. auf Apple Silicon. RAM und VRAM nicht addieren.',
    vram:'Freier VRAM der einzelnen Grafikkarte. Das Ergebnis meint vollständiges Laden auf der GPU.',
    ram:'Freier Arbeitsspeicher für CPU-Ausführung. Die Geschwindigkeit kann deutlich niedriger sein.',
  };
  const number = new Intl.NumberFormat('de-DE',{maximumFractionDigits:1});
  function update(e) {
    e?.preventDefault();
    if (!memory.checkValidity() || !memory.value) {results.textContent='Bitte freien Speicher zwischen 1 und 256 GiB eintragen.';return;}
    guidance.textContent=modeHelp[mode.value];
    const b=memory.valueAsNumber, c=Number(context.value);
    results.replaceChildren();
    const h=root.document.createElement('p');h.textContent=`Für ${number.format(b)} GiB freien Speicher und ${number.format(c)} Tokens Kontext:`;results.append(h);
    const items=root.document.createElement('ul');
    for(const m of list){
      const s=estimate(m.gb,c,b), li=root.document.createElement('li'), title=root.document.createElement('strong');
      title.textContent=m.name;li.append(title);
      const info=root.document.createElement('span'); info.textContent=`${s.status} · grob ${number.format(s.low)}–${number.format(s.high)} GiB`;li.append(info);items.append(li);
    }
    results.append(items);
  }
  form.addEventListener('submit',update);
  mode.addEventListener('change',()=>guidance.textContent=modeHelp[mode.value]);
  form.hidden=false;
  update();
})(typeof window === 'undefined' ? globalThis : window);
