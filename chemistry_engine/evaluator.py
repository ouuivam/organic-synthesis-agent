
import math
from rdkit import Chem


def evaluate_retrosynthesis(retrosynthesis_result: dict) -> dict:
    """
    Évalue les résultats d'une analyse rétrosynthétique.

    Critères :
    - Complétude des routes
    - Nombre d'étapes
    - Disponibilité des précurseurs dans le stock
    - Validité structurelle des molécules
    - Score fourni par AiZynthFinder
    - Qualité des données reçues

    Cette évaluation est informatique et ne garantit pas
    la faisabilité expérimentale d'une voie de synthèse.
    """

    # --------------------------------------------------
    # 1. Vérification du résultat
    # --------------------------------------------------

    if not isinstance(retrosynthesis_result, dict):
        return {
            "status": "error",
            "error": "Le résultat doit être un dictionnaire."
        }

    if retrosynthesis_result.get("status") != "success":
        return {
            "status": "error",
            "error": "Impossible d'évaluer une analyse échouée."
        }

    target = retrosynthesis_result.get("target", {})
    routes = retrosynthesis_result.get("routes", [])
    statistics = retrosynthesis_result.get("statistics", {})

    if not isinstance(routes, list):
        return {
            "status": "error",
            "error": "Les routes doivent être une liste."
        }

    if not isinstance(statistics, dict):
        statistics = {}

    # --------------------------------------------------
    # 2. Parcours sécurisé des routes
    # --------------------------------------------------

    molecule_nodes = []
    reaction_nodes = []

    visited_nodes = set()
    data_warnings = []

    terminal_molecules = []

    stack = list(reversed(routes))

    while stack:

        node = stack.pop()

        if not isinstance(node, dict):
            data_warnings.append(
                "Un nœud incorrect a été ignoré."
            )
            continue

        # Éviter de compter plusieurs fois le même objet
        node_id = id(node)

        if node_id in visited_nodes:
            continue

        visited_nodes.add(node_id)

        node_type = node.get("type")

        children = node.get("children", [])

        if not isinstance(children, list):
            data_warnings.append(
                "Une liste d'enfants incorrecte a été détectée."
            )
            children = []

        if node_type == "mol":

            molecule_nodes.append(node)

            if not children:
                terminal_molecules.append(node)

        elif node_type == "reaction":

            reaction_nodes.append(node)

        else:

            data_warnings.append(
                f"Type de nœud inconnu : {node_type}"
            )

        # Parcours des enfants
        stack.extend(reversed(children))

    # --------------------------------------------------
    # 3. Évaluation de la disponibilité des précurseurs
    # --------------------------------------------------

    available = []
    unavailable = []
    unknown = []

    for node in terminal_molecules:

        stock_status = node.get("in_stock")

        if stock_status is True:
            available.append(node)

        elif stock_status is False:
            unavailable.append(node)

        else:
            unknown.append(node)

    unique_available = {
        node.get("smiles")
        for node in available
        if isinstance(node.get("smiles"), str)
    }

    total_terminal = len(terminal_molecules)

    if total_terminal == 0:

        availability_message = (
            "Aucun précurseur terminal identifié."
        )

    elif unknown:

        availability_message = (
            "La disponibilité de certains précurseurs est inconnue."
        )

    elif len(available) == total_terminal:

        availability_message = (
            "Tous les précurseurs terminaux sont en stock."
        )

    else:

        availability_message = (
            "Certains précurseurs terminaux ne sont pas en stock."
        )

    availability = {
        "total_terminal_molecules": total_terminal,
        "available_in_stock": len(available),
        "not_available_in_stock": len(unavailable),
        "unknown_stock_status": len(unknown),
        "distinct_available_smiles": len(unique_available),
        "evaluation": availability_message
    }

    # --------------------------------------------------
    # 4. Vérification de la validité structurelle
    # --------------------------------------------------

    valid_molecules = 0
    invalid_molecules = 0

    for node in molecule_nodes:

        smiles = node.get("smiles")

        if not isinstance(smiles, str) or not smiles.strip():

            invalid_molecules += 1
            continue

        try:
            molecule = Chem.MolFromSmiles(smiles)

            if molecule is not None:
                valid_molecules += 1
            else:
                invalid_molecules += 1

        except Exception:
            invalid_molecules += 1

    structural_validity = {
        "valid_molecules": valid_molecules,
        "invalid_molecules": invalid_molecules,
        "is_valid": (
            invalid_molecules == 0
            and len(molecule_nodes) > 0
        )
    }

    # --------------------------------------------------
    # 5. Évaluation de la complétude
    # --------------------------------------------------

    is_solved = statistics.get(
        "is_solved",
        retrosynthesis_result.get("is_solved")
    )

    if not isinstance(is_solved, bool):
        is_solved = None

    solved_routes = statistics.get(
        "number_of_solved_routes",
        0
    )

    if (
        not isinstance(solved_routes, int)
        or isinstance(solved_routes, bool)
        or solved_routes < 0
    ):
        solved_routes = 0

    if is_solved is True:

        completeness_message = (
            "Routes complètes trouvées selon AiZynthFinder."
        )

    elif is_solved is False:

        completeness_message = (
            "Aucune route complète trouvée selon AiZynthFinder."
        )

    else:

        completeness_message = (
            "Information de complétude indisponible."
        )

    completeness = {
        "is_solved": is_solved,
        "number_of_solved_routes": solved_routes,
        "evaluation": completeness_message
    }

    # --------------------------------------------------
    # 6. Évaluation du nombre d'étapes
    # --------------------------------------------------

    number_of_steps = statistics.get(
        "number_of_steps",
        0
    )

    if (
        not isinstance(number_of_steps, (int, float))
        or isinstance(number_of_steps, bool)
        or not math.isfinite(number_of_steps)
        or number_of_steps < 0
    ):
        number_of_steps = 0

    steps = {
        "number_of_steps": number_of_steps,
        "evaluation": (
            "Nombre d'étapes disponible."
            if number_of_steps > 0
            else "Aucune étape identifiée ou information indisponible."
        )
    }

    # --------------------------------------------------
    # 7. Évaluation du score du modèle
    # --------------------------------------------------

    model_score = statistics.get("top_score")

    if (
        not isinstance(model_score, (int, float))
        or isinstance(model_score, bool)
        or not math.isfinite(model_score)
    ):
        model_score = None

    model_evaluation = {
        "top_score": model_score,
        "description": (
            "Score fourni par AiZynthFinder. "
            "Il ne représente pas une probabilité de réussite "
            "expérimentale."
        )
    }

    # --------------------------------------------------
    # 8. Statistiques générales
    # --------------------------------------------------

    general_statistics = {
        "number_of_routes": len(routes),
        "number_of_molecules": len(molecule_nodes),
        "number_of_reactions": len(reaction_nodes),
        "number_of_terminal_molecules": total_terminal
    }

    # --------------------------------------------------
    # 9. Qualité des données
    # --------------------------------------------------

    data_quality = {
        "is_valid": len(data_warnings) == 0,
        "number_of_warnings": len(data_warnings),
        "warnings": data_warnings
    }

    # --------------------------------------------------
    # 10. Résultat final
    # --------------------------------------------------

    target_smiles = None

    if isinstance(target, dict):
        target_smiles = target.get("canonical_smiles")

    return {
        "status": "success",
        "target_smiles": target_smiles,
        "completeness": completeness,
        "steps": steps,
        "availability": availability,
        "structural_validity": structural_validity,
        "model_evaluation": model_evaluation,
        "statistics": general_statistics,
        "data_quality": data_quality
    }
