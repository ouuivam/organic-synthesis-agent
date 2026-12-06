import json, os, threading, time, uuid
from pathlib import Path
from multi_agent_system.graph import run_stream
from multi_agent_system import history

PROJECT_ROOT = Path(__file__).resolve().parents[1]
JOBS_DIR = PROJECT_ROOT / "results" / "jobs"

STEPS = [
    ("coordinator", "Coordinateur", "Validation du SMILES + moteur chimique (RDKit, AiZynthFinder)"),
    ("molecule", "Analyse moléculaire", "Extraction et interprétation des descripteurs"),
    ("planning", "Planification rétrosynthétique", "Synthèse des routes retournées par le moteur"),
    ("evaluation", "Évaluation des routes", "Complétude, disponibilité, validité structurelle"),
    ("visualization", "Visualisation", "Construction de l'arbre de réactions"),
    ("report", "Rapport", "Assemblage du rapport scientifique"),
]
ORDER = [k for k, _, _ in STEPS]


def _write(job_id, data):
    JOBS_DIR.mkdir(parents=True, exist_ok=True)
    tmp = JOBS_DIR / f"{job_id}.tmp"
    tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    for _ in range(5):                      # Windows : le fichier peut être lu au même instant
        try:
            os.replace(tmp, JOBS_DIR / f"{job_id}.json")
            return
        except PermissionError:
            time.sleep(0.05)


def read(job_id):
    p = JOBS_DIR / f"{job_id}.json"
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return {"id": job_id, "state": "running", "steps": {}, "history_id": None, "error": None}


def _worker(job_id, smiles, name):
    steps = {k: "pending" for k in ORDER}
    steps["coordinator"] = "running"
    data = {"id": job_id, "state": "running", "steps": steps, "history_id": None, "error": None}
    state, t0 = {"smiles": smiles}, time.time()
    try:
        for node, update in run_stream(smiles):
            state.update(update)
            if node in steps:
                if node == "coordinator" and update.get("error"):
                    steps[node] = "error"
                    for k in ORDER[1:]:
                        steps[k] = "skipped"
                else:
                    steps[node] = "done"
                    i = ORDER.index(node)
                    if i + 1 < len(ORDER):
                        steps[ORDER[i + 1]] = "running"
                _write(job_id, data)
    except Exception as ex:
        for k, v in steps.items():
            if v == "running":
                steps[k] = "error"
        state["error"] = f"Erreur inattendue : {ex}"
        state.setdefault("final_report", f"# Analyse impossible\n\n{ex}")
    state["duration_s"] = round(time.time() - t0, 1)
    state["name"] = name
    try:
        data.update(state="done", history_id=history.save(state, name))
    except Exception as ex:
        data.update(state="failed", error=f"Sauvegarde impossible : {ex}")
    _write(job_id, data)


def start(smiles, name=""):
    job_id = uuid.uuid4().hex[:12]
    steps = {k: "pending" for k in ORDER}
    steps["coordinator"] = "running"
    _write(job_id, {"id": job_id, "state": "running", "steps": steps, "history_id": None, "error": None})
    threading.Thread(target=_worker, args=(job_id, smiles, name), daemon=True).start()
    return job_id