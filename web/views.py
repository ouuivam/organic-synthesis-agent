import html as _html
import re

import markdown as md
from django.conf import settings
from django.http import FileResponse, Http404, HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST
from rdkit import Chem
from rdkit.Chem.Draw import rdMolDraw2D

from multi_agent_system import history
from . import jobs
from .plots import build_figure

JOB_RE = re.compile(r"^[0-9a-f]{12}$")
DISCLAIMER = ("Les prédictions computationnelles ne constituent pas une validation expérimentale. "
              "Les routes de synthèse proposées doivent être examinées par des chimistes qualifiés.")
EXAMPLES = [("Éthanol", "CCO"), ("Aspirine", "CC(=O)OC1=CC=CC=C1C(=O)O"),
            ("Benzène", "c1ccccc1"), ("Caféine", "CN1C=NC2=C1C(=O)N(C(=O)N2C)C")]
TIPS = {"Formule": "Composition atomique de la molécule.",
        "Masse (g/mol)": "Masse moléculaire moyenne.",
        "LogP": "Coefficient de partage octanol/eau : indicateur de lipophilie.",
        "TPSA": "Surface polaire topologique (Å²) : liée à la perméabilité membranaire."}


def dashboard(request):
    return render(request, "web/dashboard.html", {"active": "dashboard", "recent": history.list_entries()[:3]})


def analyze(request):
    return render(request, "web/analyze.html", {
        "active": "analyze", "steps": [{"key": k, "name": n, "desc": d} for k, n, d in jobs.STEPS],
        "examples": EXAMPLES, "prefill": request.GET.get("smiles", "")[:500]})


def history_list(request):
    return render(request, "web/history.html", {"active": "history", "entries": history.list_entries()})


def about(request):
    return render(request, "web/about.html", {"active": "about", "steps": jobs.STEPS, "disclaimer": DISCLAIMER})


@require_POST
def api_start(request):
    smiles = request.POST.get("smiles", "").strip()
    name = request.POST.get("name", "").strip()[:100]
    if not smiles:
        return JsonResponse({"error": "Saisissez un SMILES avant de lancer l'analyse."}, status=400)
    if len(smiles) > 500:
        return JsonResponse({"error": "SMILES trop long (500 caractères maximum)."}, status=400)
    return JsonResponse({"job_id": jobs.start(smiles, name)})


@require_GET
def api_status(request, job_id):
    data = JOB_RE.match(job_id) and jobs.read(job_id)
    if not data:
        raise Http404
    return JsonResponse(data)


def _mol_svg(smiles):
    mol = Chem.MolFromSmiles(smiles)
    if not mol:
        return ""
    d = rdMolDraw2D.MolDraw2DSVG(420, 320)
    d.DrawMolecule(mol)
    d.FinishDrawing()
    return d.GetDrawingText()


def _render_report(text):
    # on échappe d'abord : le rapport contient du texte utilisateur et du texte LLM
    return md.markdown(_html.escape(text or ""), extensions=["extra"])


def _context(entry):
    state = entry["state"]
    ctx = {"entry": entry, "state": state, "active": "analyze",
           "name": state.get("name") or entry.get("name") or "",
           "report_html": _render_report(state.get("final_report")),
           "disclaimer": DISCLAIMER}
    if state.get("error"):
        return ctx
    r = state["result"]
    m, rs, ev, tree = r["molecule"], r["retrosynthesis"], r["evaluation"], r["reaction_tree"]
    st_, a, c, sv = rs["statistics"], ev["availability"], ev["completeness"], ev["structural_validity"]

    def metric(label, value, hint=""):
        return {"label": label, "value": value, "hint": hint, "tip": TIPS.get(label, "")}

    ctx["metrics"] = [
        metric("Formule", m["formula"], "Formule brute"),
        metric("Masse (g/mol)", f'{m["molecular_weight"]:.2f}', "Masse moléculaire"),
        metric("LogP", f'{m["logP"]:.2f}', "Lipophilie"),
        metric("TPSA", f'{m["tpsa"]:.1f}', "Å²"),
        metric("Atomes", m["number_of_atoms"], "Atomes lourds"),
        metric("Liaisons", m["number_of_bonds"], "Liaisons"),
    ]
    ctx["mol"] = m
    ctx["mol_svg"] = _mol_svg(m["canonical_smiles"])

    ctx["agents"] = [
        {"icon": "🧭", "title": "Coordinateur", "source": None, "text": "",
         "raw": [("SMILES reçu", state["smiles"]), ("Validation", "Valide"), ("Statut du moteur", r["status"]),
                 ("Durée totale du workflow (s)", state.get("duration_s"))]},
        {"icon": "🔬", "title": "Analyse moléculaire", "source": state.get("molecule_source"),
         "text": state.get("molecule_report", ""),
         "raw": [(k, m[k]) for k in ("formula", "molecular_weight", "number_of_atoms", "number_of_bonds", "logP", "tpsa")]},
        {"icon": "🗺️", "title": "Planification rétrosynthétique", "source": state.get("planning_source"),
         "text": state.get("planning_report", ""),
         "note": "Le score du modèle n'est pas une probabilité de réussite expérimentale.",
         "raw": [("Résolu", st_.get("is_solved")), ("Routes (stats AiZynthFinder)", st_.get("number_of_routes")),
                 ("Routes résolues", st_.get("number_of_solved_routes")), ("Étapes", st_.get("number_of_steps")),
                 ("Durée de recherche (s)", round(st_.get("search_time", 0), 2)),
                 ("Meilleur score du modèle", round(st_.get("top_score", 0), 4))]},
        {"icon": "✅", "title": "Évaluation", "source": state.get("evaluation_source"),
         "text": state.get("evaluation_report", ""),
         "raw": [("Complétude", c["evaluation"]),
                 ("Précurseurs en stock", f'{a["available_in_stock"]}/{a["total_terminal_molecules"]}'),
                 ("Molécules valides / invalides", f'{sv["valid_molecules"]} / {sv["invalid_molecules"]}'),
                 ("Avertissements", ", ".join(ev["data_quality"]["warnings"]) or "Aucun")]},
    ]

    routes = sorted({n.get("route_number") for n in tree["nodes"] if n.get("route_number") is not None})
    figs = {"all": build_figure(tree)}
    for rt in routes:
        figs[str(rt)] = build_figure(tree, rt)
    ctx.update(routes=routes, figs=figs, n_routes_stats=st_.get("number_of_routes"))

    total = max(a["total_terminal_molecules"], 1)
    ctx["avail_bars"] = [(lbl, val, round(100 * val / total), col) for lbl, val, col in (
        ("En stock", a["available_in_stock"], "#10B981"),
        ("Hors stock", a["not_available_in_stock"], "#EF4444"),
        ("Statut inconnu", a["unknown_stock_status"], "#94A3B8"))]
    ctx["eval_metrics"] = [
        metric("Routes résolues", c["number_of_solved_routes"], "Complétude"),
        metric("Étapes", ev["steps"]["number_of_steps"], ev["steps"]["evaluation"]),
        metric("Molécules valides", sv["valid_molecules"], f'{sv["invalid_molecules"]} invalides'),
        metric("Avertissements", ev["data_quality"]["number_of_warnings"], "Qualité des données"),
    ]
    ctx["avail_text"] = a["evaluation"]
    ctx["warnings"] = ev["data_quality"]["warnings"]
    return ctx


def result(request, aid):
    entry = history.get(aid)
    if not entry:
        raise Http404
    return render(request, "web/result.html", _context(entry))


def report_md(request, aid):
    entry = history.get(aid)
    if not entry:
        raise Http404
    resp = HttpResponse(entry["state"].get("final_report", ""), content_type="text/markdown; charset=utf-8")
    resp["Content-Disposition"] = 'attachment; filename="rapport_retrosynthese.md"'
    return resp


def tree_png(request, aid):
    entry = history.get(aid)
    path = ((entry or {}).get("state") or {}).get("visualization_path")
    if not path:
        raise Http404
    full = (settings.BASE_DIR / path).resolve()
    if (settings.BASE_DIR / "results").resolve() not in full.parents or not full.is_file():
        raise Http404
    return FileResponse(open(full, "rb"), content_type="image/png", as_attachment=True, filename=full.name)