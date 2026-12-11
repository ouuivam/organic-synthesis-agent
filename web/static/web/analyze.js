/* Nouvelle analyse : saisie, exemples, lancement et suivi de progression.
   Contrat backend inchangé : POST api_start (smiles, name, CSRF) puis sondage api_status. */
const STEPS = JSON.parse(document.getElementById('steps-data').textContent);
const cfg = document.getElementById('cfg').dataset;
const form = document.getElementById('analysis-form');
const errBox = document.getElementById('form-error');
const smilesInput = document.getElementById('smiles');
const nameInput = document.getElementById('name');
const select = document.getElementById('example');
const goBtn = document.getElementById('go');

/* Libellés orientés utilisateur (les clés viennent du backend ; repli sur ses libellés). */
const FRIENDLY = {
  coordinator: ['Validation de la molécule', 'Vérification de la structure saisie'],
  molecule: ['Analyse de la structure', 'Formule, masse et propriétés de la molécule cible'],
  planning: ['Recherche des voies rétrosynthétiques', 'Exploration des transformations et des précurseurs'],
  evaluation: ['Examen des voies proposées', 'Cohérence et complétude des routes obtenues'],
  visualization: ['Construction de l\'arbre de réactions', 'Schéma interactif des voies de synthèse'],
  report: ['Rédaction du rapport', 'Synthèse scientifique des résultats'],
};
const ICON_TXT = { pending: '', running: '', done: '', error: '', skipped: '–' };
const LABEL = { pending: 'En attente', running: 'En cours', done: 'Terminé', error: 'Erreur', skipped: 'Non exécuté' };
const BADGE = { pending: 'b-gray', running: 'b-teal', done: 'b-green', error: 'b-red', skipped: 'b-gray' };

function esc(s) { const d = document.createElement('div'); d.textContent = s == null ? '' : String(s); return d.innerHTML; }
function showError(msg) { errBox.textContent = msg; errBox.style.display = 'block'; }
function setBusy(busy) {
  goBtn.disabled = busy;
  goBtn.classList.toggle('is-loading', busy);
  document.getElementById('go-label').textContent = busy ? 'Analyse en cours…' : 'Lancer l\'analyse rétrosynthétique';
}
function updateCount() { document.getElementById('smi-count').textContent = smilesInput.value.length + ' / 500'; }

/* --- Exemples : dédoublonnage de la liste fournie par le serveur --- */
(function dedupeBackendExamples() {
  const known = new Set(Array.from(select.querySelectorAll('optgroup:not(#ex-backend) option')).map(o => o.value));
  const grp = document.getElementById('ex-backend');
  Array.from(grp.querySelectorAll('option')).forEach(o => { if (known.has(o.value)) o.remove(); });
  if (!grp.querySelector('option')) grp.remove();
})();

function markGallery(smiles) {
  document.querySelectorAll('.ex-card').forEach(c => c.classList.toggle('sel', !!smiles && c.dataset.smiles === smiles));
}
function applyExample(smiles, name) {
  smilesInput.value = smiles; nameInput.value = name || '';
  const match = Array.from(select.options).find(o => o.value === smiles);
  select.value = match ? match.value : '';
  markGallery(smiles); updateCount(); errBox.style.display = 'none';
}

select.addEventListener('change', (e) => {
  const opt = e.target.selectedOptions[0];
  if (e.target.value) applyExample(e.target.value, opt.dataset.name);
});
document.querySelectorAll('.ex-card').forEach(card => card.addEventListener('click', () => {
  applyExample(card.dataset.smiles, card.dataset.name);
  form.scrollIntoView({ behavior: 'smooth', block: 'center' });
  smilesInput.focus({ preventScroll: true });
}));
document.getElementById('clear').addEventListener('click', () => {
  smilesInput.value = ''; nameInput.value = ''; select.value = '';
  markGallery(''); updateCount(); errBox.style.display = 'none';
});
smilesInput.addEventListener('input', () => { markGallery(smilesInput.value.trim()); updateCount(); });
updateCount(); markGallery(smilesInput.value.trim());

/* --- Progression --- */
function render(steps) {
  steps = steps || {};
  const done = STEPS.filter(s => steps[s.key] === 'done').length;
  document.getElementById('progress-title').textContent = 'Analyse en cours';
  document.getElementById('progress-count').textContent = `${done} / ${STEPS.length} étapes`;
  document.getElementById('pbar-fill').style.width = Math.round(100 * done / STEPS.length) + '%';
  document.getElementById('steps').innerHTML = STEPS.map((s, i) => {
    const st = steps[s.key] || 'pending';
    const [name, desc] = FRIENDLY[s.key] || [s.name, s.desc];
    return `<li data-s="${st}"><span class="dotx" aria-hidden="true">${st === 'pending' ? i + 1 : ICON_TXT[st]}</span>
      <div><div class="s-name">${esc(name)}</div><div class="s-desc">${esc(desc)}</div></div>
      <span class="badge ${BADGE[st]}">${LABEL[st]}</span></li>`;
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
      render(data.steps || {});
      if (data.state === 'done' && data.history_id) {
        clearInterval(timer);
        window.location = cfg.result.replace('00000000-000000-0000', data.history_id);
      } else if (data.state === 'failed') {
        clearInterval(timer);
        showError(data.error || "L'analyse a échoué.");
        setBusy(false);
      }
    } catch (e) {
      if (++failures >= 5) {
        clearInterval(timer);
        showError('Connexion au serveur perdue. Rechargez la page et consultez l\'historique.');
        setBusy(false);
      }
    }
  }, 1000);
}

form.addEventListener('submit', async (ev) => {
  ev.preventDefault();
  errBox.style.display = 'none';
  setBusy(true);
  try {
    const r = await fetch(cfg.start, {
      method: 'POST',
      headers: { 'X-CSRFToken': form.elements.csrfmiddlewaretoken.value },
      body: new FormData(form),
    });
    const data = await r.json();
    if (!r.ok) { showError(data.error || 'Requête invalide.'); setBusy(false); return; }
    document.getElementById('empty').style.display = 'none';
    const prog = document.getElementById('progress');
    prog.style.display = 'block';
    const init = {}; STEPS.forEach(s => init[s.key] = 'pending'); init[STEPS[0].key] = 'running';
    render(init);
    prog.scrollIntoView({ behavior: 'smooth', block: 'start' });
    poll(data.job_id);
  } catch (e) {
    showError('Impossible de contacter le serveur.');
    setBusy(false);
  }
});
