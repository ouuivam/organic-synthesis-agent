
import os
import hashlib

import networkx as nx
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from chemistry_engine import analyze_molecule
from .llm import ask_llm


# ============================================================
# 1. REGLES COMMUNES AUX AGENTS
# ============================================================

RULES = (
    "Tu es un assistant d'analyse en chimie computationnelle. "
    "Réponds en français, en 3 à 5 phrases. "
    "Utilise UNIQUEMENT les données fournies, n'invente aucune information chimique. "
    "Un score de modèle n'est pas une probabilité de réussite expérimentale."
)


# ============================================================
# 2. ENRICHISSEMENT DES REPONSES AVEC GEMINI
# ============================================================

def _enrich(role: str, facts: str):
    """
    Enrichit les informations avec Gemini si disponible.

    Retourne :
        (texte, "gemini") si Gemini a généré une réponse.
        (faits, "faits") si Gemini est indisponible.
    """

    llm_text = ask_llm(
        f"{RULES} Rôle : {role}.",
        facts
    )

    if not llm_text:
        return facts, "faits"

    # Gemini peut retourner une liste de blocs de contenu
    if isinstance(llm_text, list):
        texts = [
            item.get("text", "")
            for item in llm_text
            if isinstance(item, dict)
            and item.get("type") == "text"
        ]

        llm_text = "\n".join(
            text.strip() for text in texts if text.strip()
        )

    # Gestion d'un éventuel dictionnaire
    elif isinstance(llm_text, dict):
        llm_text = llm_text.get("text", "")

    # Vérification du résultat final
    if not isinstance(llm_text, str) or not llm_text.strip():
        return facts, "faits"

    return llm_text.strip(), "gemini"


# ============================================================
# 3. AGENT COORDINATEUR
# ============================================================

def coordinator(state):
    """
    Lance l'analyse chimique avec le moteur de P1.
    """

    try:
        result = analyze_molecule(state["smiles"])

    except Exception as e:
        return {
            "result": None,
            "error": str(e)
        }

    if not isinstance(result, dict):
        return {
            "result": None,
            "error": "Le moteur chimique a retourné un résultat invalide."
        }

    if result.get("status") != "success":
        return {
            "result": result,
            "error": str(result.get("error", "Erreur inconnue"))
        }

    return {
        "result": result,
        "error": None
    }


# ============================================================
# 4. AGENT D'ANALYSE MOLECULAIRE
# ============================================================

def molecule_agent(state):
    """
    Analyse les propriétés moléculaires de la molécule cible.
    """

    m = state["result"]["molecule"]

    facts = (
        f"SMILES canonique : {m['canonical_smiles']} | "
        f"Formule : {m['formula']} | "
        f"Masse moléculaire : {m['molecular_weight']} | "
        f"Nombre d'atomes : {m['number_of_atoms']} | "
        f"Nombre de liaisons : {m['number_of_bonds']} | "
        f"logP : {m['logP']} | "
        f"TPSA : {m['tpsa']}"
    )

    text, src = _enrich(
        "analyse moléculaire",
        facts
    )

    return {
        "molecule_report": text,
        "molecule_source": src
    }


# ============================================================
# 5. AGENT DE PLANIFICATION RETROSYNTHETIQUE
# ============================================================

def planning_agent(state):
    """
    Analyse les résultats de la recherche rétrosynthétique.
    """

    r = state["result"]["retrosynthesis"]
    s = r.get("statistics", {})

    facts = (
        f"Résolu : {r.get('is_solved')} | "
        f"Nombre de routes : {s.get('number_of_routes')} | "
        f"Routes résolues : {s.get('number_of_solved_routes')} | "
        f"Nombre d'étapes : {s.get('number_of_steps')} | "
        f"Temps de recherche : {s.get('search_time')} | "
        f"Meilleur score : {s.get('top_score')}"
    )

    text, src = _enrich(
        "planification rétrosynthétique",
        facts
    )

    return {
        "planning_report": text,
        "planning_source": src
    }


# ============================================================
# 6. AGENT D'EVALUATION
# ============================================================

def evaluation_agent(state):
    """
    Évalue la disponibilité, la complétude et la validité
    des résultats de la rétrosynthèse.
    """

    ev = state["result"]["evaluation"]

    a = ev["availability"]
    c = ev["completeness"]
    sv = ev["structural_validity"]
    dq = ev.get("data_quality", {})

    facts = (
        f"Complétude : {c.get('evaluation')} | "
        f"Disponibilité : {a.get('available_in_stock')}/"
        f"{a.get('total_terminal_molecules')} précurseurs en stock "
        f"({a.get('evaluation')}) | "
        f"Molécules valides : {sv.get('valid_molecules')} | "
        f"Molécules invalides : {sv.get('invalid_molecules')} | "
        f"Avertissements : {dq.get('warnings', [])}"
    )

    text, src = _enrich(
        "évaluation des routes",
        facts
    )

    return {
        "evaluation_report": text,
        "evaluation_source": src
    }


# ============================================================
# 7. FONCTION UTILITAIRE POUR LES IDENTIFIANTS
# ============================================================

def _ids(items):
    """
    Récupère les identifiants depuis une liste de dictionnaires
    ou une liste d'identifiants simples.
    """

    return {
        i["id"] if isinstance(i, dict) else i
        for i in (items or [])
    }


# ============================================================
# 8. AGENT DE VISUALISATION
# ============================================================

def visualization_agent(state):
    """
    Génère une représentation graphique de l'arbre
    rétrosynthétique avec NetworkX et Matplotlib.
    """

    tree = state["result"]["reaction_tree"]

    G = nx.DiGraph()

    # Création des nœuds
    for n in tree.get("nodes", []):
        G.add_node(
            n["id"],
            type=n.get("type"),
            smiles=n.get("smiles", "")
        )

    # Création des relations entre les nœuds
    for e in tree.get("edges", []):
        G.add_edge(
            e["source"],
            e["target"]
        )

    # Identification des différents types de nœuds
    roots = _ids(tree.get("roots"))
    available = _ids(tree.get("available_leaves"))
    unavailable = _ids(tree.get("unavailable_leaves"))

    # Disposition en couches
    pos = {}

    if G.number_of_nodes() > 0:
        try:
            for depth, layer in enumerate(
                nx.topological_generations(G)
            ):
                for i, node in enumerate(layer):
                    pos[node] = (
                        i - (len(layer) - 1) / 2,
                        -depth
                    )

        except nx.NetworkXUnfeasible:
            pos = nx.spring_layout(G, seed=42)

    # Couleurs et étiquettes des nœuds
    colors = []
    labels = {}

    for node, data in G.nodes(data=True):

        if data["type"] == "reaction":
            colors.append("#F4A261")
            labels[node] = "R"

        else:
            if node in roots:
                colors.append("#4A90D9")

            elif node in available:
                colors.append("#6BBF59")

            elif node in unavailable:
                colors.append("#E76F51")

            else:
                colors.append("#BBBBBB")

            smiles = data.get("smiles", "")

            labels[node] = (
                smiles if len(smiles) <= 14
                else smiles[:12] + "..."
            )

    # Création du dossier de résultats
    os.makedirs("results", exist_ok=True)

    # Nom unique basé sur le SMILES cible
    target_smiles = tree.get(
        "target_smiles",
        state.get("smiles", "")
    )

    tag = hashlib.md5(
        target_smiles.encode("utf-8")
    ).hexdigest()[:8]

    path = os.path.join(
        "results",
        f"reaction_tree_{tag}.png"
    )

    # Génération de l'image
    fig, ax = plt.subplots(figsize=(14, 7))

    if G.number_of_nodes() > 0:
        nx.draw(
            G,
            pos,
            ax=ax,
            with_labels=True,
            labels=labels,
            node_color=colors,
            node_size=1800,
            font_size=7,
            arrows=True,
            edge_color="#666666"
        )

    else:
        ax.text(
            0.5,
            0.5,
            "Aucun nœud disponible dans l'arbre rétrosynthétique",
            ha="center",
            va="center",
            transform=ax.transAxes
        )

    ax.set_title(
        f"Arbre rétrosynthétique : {target_smiles}"
    )

    fig.savefig(
        path,
        dpi=150,
        bbox_inches="tight"
    )

    plt.close(fig)

    return {
        "visualization_path": path
    }


# ============================================================
# 9. PRECAUTIONS D'INTERPRETATION
# ============================================================

PRECAUTIONS = """\
- Un score de modèle n'est pas une probabilité de réussite expérimentale.
- Une route résolue par AiZynthFinder n'est pas une validation expérimentale.
- La présence d'un précurseur dans ZINC ne garantit pas sa disponibilité commerciale réelle.
- Le statut « en stock » dépend de la base de stock locale utilisée par AiZynthFinder.
- Les propositions doivent être validées par des spécialistes.
"""


# ============================================================
# 10. AGENT DE GENERATION DU RAPPORT FINAL
# ============================================================

def report_agent(state):
    """
    Assemble les résultats des différents agents
    dans un rapport final.
    """

    report = f"""# Rapport d'analyse rétrosynthétique

**Molécule cible (SMILES)** : `{state['smiles']}`

## 1. Analyse moléculaire
{state['molecule_report']}

Source : {state.get('molecule_source', 'non renseignée')}

## 2. Planification rétrosynthétique
{state['planning_report']}

Source : {state.get('planning_source', 'non renseignée')}

## 3. Évaluation des routes
{state['evaluation_report']}

Source : {state.get('evaluation_source', 'non renseignée')}

## 4. Arbre de réactions
Image générée : `{state.get('visualization_path', 'non disponible')}`

## 5. Précautions d'interprétation
{PRECAUTIONS}
"""

    return {
        "final_report": report
    }


# ============================================================
# 11. AGENT DE GESTION DES ERREURS
# ============================================================

def error_agent(state):
    """
    Produit un rapport explicatif si l'analyse échoue.
    """

    msg = state.get("error") or "Erreur inconnue"

    report = f"""# Analyse impossible

**SMILES fourni** : `{state['smiles']}`

**Raison** : {msg}

Vérifie la syntaxe du SMILES (ex. `CCO` pour l'éthanol) et réessaie.
"""

    return {
        "final_report": report
    }
