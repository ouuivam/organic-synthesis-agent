
from rdkit import Chem


def evaluate_retrosynthesis(retrosynthesis_result: dict) -> dict:
    """
    Évalue les routes rétrosynthétiques proposées par AiZynthFinder.
    Analyse récursivement les molécules et les réactions.
    """

    # 1. Vérifier le résultat reçu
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

    # 2. Parcourir récursivement l'arbre
    molecule_nodes = []
    reaction_nodes = []

    def explore(node):
        if not isinstance(node, dict):
            return

        node_type = node.get("type")

        if node_type == "mol":
            molecule_nodes.append(node)

        elif node_type == "reaction":
            reaction_nodes.append(node)

        children = node.get("children", [])

        if isinstance(children, list):
            for child in children:
                explore(child)

    for route in routes:
        explore(route)

    # 3. Identifier les molécules terminales
    terminal_molecules = []

    def find_leaves(node):
        if not isinstance(node, dict):
            return

        children = node.get("children", [])

        if node.get("type") == "mol" and not children:
            terminal_molecules.append(node)

        if isinstance(children, list):
            for child in children:
                find_leaves(child)

    for route in routes:
        find_leaves(route)

    # 4. Évaluer la disponibilité des précurseurs
    available = [
        node for node in terminal_molecules
        if node.get("in_stock") is True
    ]

    unavailable = [
        node for node in terminal_molecules
        if node.get("in_stock") is False
    ]

    unique_available = {
        node.get("smiles") for node in available
        if node.get("smiles")
    }

    availability = {
        "total_terminal_molecules": len(terminal_molecules),
        "available_in_stock": len(available),
        "not_available_in_stock": len(unavailable),
        "distinct_available_smiles": len(unique_available),
        "evaluation": (
            "Tous les précurseurs terminaux sont en stock"
            if terminal_molecules and len(available) == len(terminal_molecules)
            else "Certains précurseurs terminaux ne sont pas en stock"
            if terminal_molecules
            else "Aucun précurseur terminal identifié"
        )
    }

    # 5. Vérifier la validité structurelle
    valid_molecules = 0
    invalid_molecules = 0

    for node in molecule_nodes:
        smiles = node.get("smiles")

        if isinstance(smiles, str) and Chem.MolFromSmiles(smiles):
            valid_molecules += 1
        else:
            invalid_molecules += 1

    structural_validity = {
        "valid_molecules": valid_molecules,
        "invalid_molecules": invalid_molecules,
        "is_valid": (
            invalid_molecules == 0 and len(molecule_nodes) > 0
        )
    }

    # 6. Évaluer la complétude
    is_solved = statistics.get("is_solved", False)

    completeness = {
        "is_solved": is_solved,
        "number_of_solved_routes": statistics.get(
            "number_of_solved_routes", 0
        ),
        "evaluation": (
            "Routes complètes trouvées"
            if is_solved
            else "Aucune route complète trouvée"
        )
    }

    # 7. Évaluer le nombre d'étapes
    number_of_steps = statistics.get("number_of_steps", 0)

    steps = {
        "number_of_steps": number_of_steps,
        "evaluation": (
            "Nombre d'étapes disponible"
            if number_of_steps > 0
            else "Aucune étape identifiée"
        )
    }

    # 8. Récupérer le score du modèle
    model_score = statistics.get("top_score")

    model_evaluation = {
        "top_score": model_score,
        "description": (
            "Score fourni par AiZynthFinder, non assimilable "
            "à une probabilité de réussite expérimentale."
        )
    }

    # 9. Retourner l'évaluation complète
    return {
        "status": "success",
        "target_smiles": (
            target.get("canonical_smiles")
            if isinstance(target, dict)
            else None
        ),
        "completeness": completeness,
        "steps": steps,
        "availability": availability,
        "structural_validity": structural_validity,
        "model_evaluation": model_evaluation,
        "statistics": {
            "number_of_molecules": len(molecule_nodes),
            "number_of_reactions": len(reaction_nodes),
            "number_of_terminal_molecules": len(terminal_molecules)
        }
    }
