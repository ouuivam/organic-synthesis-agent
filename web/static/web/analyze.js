const STEPS = JSON.parse(document.getElementById('steps-data').textContent);
const cfg = document.getElementById('cfg').dataset;
const form = document.getElementById('analysis-form');
const errBox = document.getElementById('form-error');
const BADGES = {
  pending: ['En attente', 'b-gray'], running: ['En cours', 'b-amber'], done: ['Terminé', 'b-green'],
  error: ['Erreur', 'b-red'], skipped: ['Non exécuté', 'b-gray'],
};

function showError(msg) { errBox.textContent = msg; errBox.style.display = 'block'; }

document.getElementById('example').addEventListener('change', (e) => {
  const opt = e.target.selectedOptions[0];
  if (e.target.value) {
    form.smiles.value = e.target.value;
    form.name.value = opt.dataset.name;
  }
});

document.getElementById('clear').addEventListener('click', () => {
  form.smiles.value = ''; form.name.value = ''; document.getElementById('example').value = '';
  errBox.style.display = 'none';
});

function render(steps, state) {
  const done = STEPS.filter(s => steps[s.key] === 'done').length;
  document.getElementById('progress-title').textContent = `Workflow des agents : ${done}/${STEPS.length} terminés`;
  document.getElementById('steps').innerHTML = STEPS.map(s => {
    const [label, cls] = BADGES[steps[s.key] || 'pending'];
    return `<div class="step"><div><div class="s-name">${s.name}</div><div class="s-desc">${s.desc}</div></div>
            <span class="badge ${cls}">${label}</span></div>`;
  }).join('');
}

async function poll(jobId) {
  let failures = 0;
  const url = cfg.status.replace('JOBID', jobId);
  const timer = setInterval(async () => {
    try {
      const r = await fetch(url);
      if (!r.ok) throw new Error(r.status);
      const data = await r.json();
      failures = 0;
      render(data.steps || {}, data.state);
      if (data.state === 'done' && data.history_id) {
        clearInterval(timer);
        window.location = cfg.result.replace('00000000-000000-0000', data.history_id);
      } else if (data.state === 'failed') {
        clearInterval(timer);
        showError(data.error || "L'analyse a échoué.");
        document.getElementById('go').disabled = false;
      }
    } catch (e) {
      if (++failures >= 5) {
        clearInterval(timer);
        showError('Connexion au serveur perdue. Rechargez la page et consultez l\'historique.');
        document.getElementById('go').disabled = false;
      }
    }
  }, 1000);
}

form.addEventListener('submit', async (ev) => {
  ev.preventDefault();
  errBox.style.display = 'none';
  const btn = document.getElementById('go');
  btn.disabled = true;
  try {
    const r = await fetch(cfg.start, {
      method: 'POST',
      headers: { 'X-CSRFToken': form.csrfmiddlewaretoken.value },
      body: new FormData(form),
    });
    const data = await r.json();
    if (!r.ok) { showError(data.error || 'Requête invalide.'); btn.disabled = false; return; }
    document.getElementById('empty').style.display = 'none';
    document.getElementById('progress').style.display = 'block';
    const init = {}; STEPS.forEach(s => init[s.key] = 'pending'); init[STEPS[0].key] = 'running';
    render(init);
    poll(data.job_id);
  } catch (e) {
    showError('Impossible de contacter le serveur.');
    btn.disabled = false;
  }
});