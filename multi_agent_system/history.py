import json, os, uuid, datetime as dt
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DIR = str(PROJECT_ROOT / "results" / "history")

def save(state: dict, name: str = "") -> str:
    os.makedirs(DIR, exist_ok=True)
    aid = dt.datetime.now().strftime("%Y%m%d-%H%M%S") + "-" + uuid.uuid4().hex[:4]
    result = state.get("result") or {}
    stats = (result.get("retrosynthesis") or {}).get("statistics") or {}
    entry = {
        "id": aid,
        "timestamp": dt.datetime.now().strftime("%d/%m/%Y %H:%M"),
        "smiles": state.get("smiles"),
        "name": name,
        "status": "error" if state.get("error") else "success",
        "routes": stats.get("number_of_routes"),
        "solved_routes": stats.get("number_of_solved_routes"),
        "state": state,
    }
    with open(os.path.join(DIR, f"{aid}.json"), "w", encoding="utf-8") as f:
        json.dump(entry, f, ensure_ascii=False, default=str)
    return aid

def list_entries() -> list:
    if not os.path.isdir(DIR):
        return []
    out = []
    for fn in os.listdir(DIR):
        if fn.endswith(".json"):
            try:
                with open(os.path.join(DIR, fn), encoding="utf-8") as f:
                    out.append(json.load(f))
            except Exception:
                pass
    return sorted(out, key=lambda e: e["id"], reverse=True)

def get(aid: str):
    import re
    if not re.fullmatch(r"\d{8}-\d{6}-[0-9a-f]{4}", aid or ""):
        return None
    p = os.path.join(DIR, f"{aid}.json")
    if not os.path.isfile(p):
        return None
    with open(p, encoding="utf-8") as f:
        return json.load(f)