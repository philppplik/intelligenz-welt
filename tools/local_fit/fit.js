/* Advisory memory bands. No device inspection, storage, or requests. */
(function (root) {
  'use strict';
  const contexts = [2048,4096,8192,16384,32000];
  const roundUp = n => Math.ceil(n * 2) / 2;
  function estimate(pkgGB, context, budget) {
    if (!Number.isFinite(pkgGB) || pkgGB <= 0 || !Number.isFinite(budget) || budget < 0 || !contexts.includes(context)) return null;
    const weights = pkgGB * 1e9 / 2 ** 30;
    // Planning allowances only. Neither architecture-specific KV sizing nor device measurements.
    const low = roundUp(weights + 0.75 + context / 4096 * 0.25);
    const high = roundUp(weights * 1.15 + 1.25 + context / 4096 * 0.75);
    return {low, high, fit: budget >= high ? 'room' : budget >= low ? 'tight' : 'short', delta: budget - high};
  }
  function diskState(size, freeGB) {
    if (freeGB == null) return null;
    // Registry sizes are rounded; warn when even the listed package size is close.
    return freeGB < size ? 'short' : freeGB < size * 1.15 ? 'tight' : 'room';
  }
  function filterPackages(packages, values) {
    const query = values.query.trim().toLocaleLowerCase('de');
    return packages
      .filter(m => `${m.name} ${m.tag} ${m.fmt}`.toLocaleLowerCase('de').includes(query))
      .map(m => ({...m, memory:estimate(m.gb,values.context,values.budget), disk:diskState(m.gb,values.disk)}))
      .filter(m => values.filter === 'all' || (values.filter === 'room' ? m.memory.fit === 'room' : m.memory.fit !== 'short'));
  }
  if (typeof module !== 'undefined') module.exports = {estimate,diskState,filterPackages};
  if (!root.document) return;
  const doc = root.document;
  const form = doc.querySelector('#local-fit');
  if (!form) return;
  const list = JSON.parse(doc.querySelector('#local-fit-catalog').textContent).packages;
  const fields = form.elements;
  const results = doc.querySelector('#local-fit-results');
  const summary = doc.querySelector('#local-fit-summary');
  const guidance = doc.querySelector('#local-fit-guidance');
  const modeHelp = {
    shared:'Nur freien gemeinsam genutzten Speicher eintragen, etwa bei Apple Silicon. RAM und VRAM nicht addieren.',
    vram:'Freier VRAM einer einzelnen GPU. Die Schätzung setzt voraus, dass alles auf diese GPU geladen wird.',
    ram:'Freier Arbeitsspeicher für CPU-Ausführung. Genug RAM sagt nichts über die Geschwindigkeit aus.',
  };
  const labels = {room:'Puffer vorhanden',tight:'Knapp, testen',short:'Eher zu wenig Speicher'};
  const diskLabels = {room:'Paketgröße gedeckt',tight:'Platz knapp',short:'Paket größer als freier Platz'};
  const number = new Intl.NumberFormat('de-DE',{maximumFractionDigits:3});
  const fmt = n => number.format(n);
  function el(tag,text,cls) {
    const node = doc.createElement(tag);
    if (text) node.textContent = text;
    if (cls) node.className = cls;
    return node;
  }
  function update(e) {
    e?.preventDefault();
    guidance.textContent = modeHelp[fields.mode.value];
    results.replaceChildren();
    if (!form.checkValidity()) {summary.textContent='Bitte die markierten Eingaben prüfen.';return;}
    const free = fields.memory.valueAsNumber, reserve = fields.reserve.valueAsNumber, context = Number(fields.context.value);
    if (reserve > free) {summary.textContent='Die zusätzliche Reserve darf nicht größer als der freie Speicher sein.';return;}
    const budget = free - reserve, disk = fields.disk.value ? fields.disk.valueAsNumber : null;
    const models = filterPackages(list,{query:fields.query.value,filter:fields.filter.value,context,budget,disk});
    summary.textContent = `${models.length} von ${list.length} Paketen · ${fmt(budget)} GiB nutzbar · ${fmt(context)} Tokens`;
    if (!models.length) {results.append(el('p','Keine Treffer. Wähle „Alle Pakete“, prüfe den Suchbegriff oder reduziere den Kontext.'));return;}
    const items = el('ul');
    for (const m of models) {
      const row = el('li'), main = el('div',null,'lfit-model'), metrics = el('div',null,'lfit-metrics');
      const link = el('a',m.name); link.href=m.url;
      main.append(link,el('small',`${m.tag} · ${m.fmt} · ${fmt(m.gb)} GB Download`));
      const {low,high,fit,delta} = m.memory;
      metrics.append(el('strong',labels[fit],`lfit-status lfit-${fit}`),el('span',`${fmt(low)}–${fmt(high)} GiB geschätzt`));
      metrics.append(el('small',delta === 0 ? 'Genau an der oberen Schätzung' : delta > 0 ? `${fmt(delta)} GiB über der oberen Schätzung` : `${fmt(-delta)} GiB bis zur oberen Schätzung`));
      if (m.disk) metrics.append(el('small',`Platte: ${diskLabels[m.disk]}`));
      row.append(main,metrics);items.append(row);
    }
    results.append(items);
  }
  form.addEventListener('submit',update);
  form.addEventListener('change',update);
  fields.query.addEventListener('input',update);
  form.addEventListener('reset',()=>root.setTimeout(update,0));
  form.hidden = false;
  update();
})(typeof window === 'undefined' ? globalThis : window);
