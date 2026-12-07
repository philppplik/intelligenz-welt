(() => {
  'use strict';
  const by = (id) => document.getElementById(id);
  const task = by('iwl-task'), sample = by('iwl-sample'), input = by('iwl-text');
  const output = by('iwl-result'), run = by('iwl-run'), copy = by('iwl-copy'), status = by('iwl-status');
  const data = JSON.parse(by('iwl-examples').textContent);
  const selected = () => data[Number(sample.value)];
  const refresh = () => {
    input.textContent = selected().text;
    output.textContent = 'Wähle eine Aufgabe und starte das Beispiel.';
    status.textContent = '';
    copy.disabled = true;
  };
  sample.addEventListener('change', refresh);
  task.addEventListener('change', refresh);
  run.addEventListener('click', () => {
    output.textContent = selected().results[task.value];
    status.textContent = 'Beispiel geladen.';
    copy.disabled = false;
  });
  copy.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(output.textContent);
      status.textContent = 'Kopiert.';
    } catch {
      status.textContent = 'Kopieren nicht verfügbar. Du kannst den Text direkt markieren.';
    }
  });
  const preselect = new URLSearchParams(location.search).get('aufgabe');
  if (['zusammenfassen','erklaeren','entwurf'].includes(preselect)) {
    task.value = preselect;
    sample.value = ({zusammenfassen:'0',erklaeren:'1',entwurf:'0'})[preselect];
    refresh();
  }
  run.disabled = false;
})();
