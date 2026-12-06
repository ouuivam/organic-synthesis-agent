
def build_reaction_tree(retrosynthesis_result: dict) -> dict:
    """
    Construit un arbre rétrosynthétique à partir des résultats
    fournis par AiZynthFinder.

    Chaque route candidate est représentée par une branche.
    """

    # Vérifier le résultat reçu
    if not isinstance(retrosynthesis_result, dict):
        return {
            "status": "error",
            "error": "Le résultat doit être un dictionnaire."
        }

    if retrosynthesis_result.get("status") != "success":
        return {
            "status": "error",
            "error": "Impossible de construire l'arbre."
        }

    routes = retrosynthesis_result.get("routes", [])

    if not isinstance(routes, list) or not routes:
        return {
            "status": "error",
            "error": "Aucune route rétrosynthétique disponible."
        }

    # Structures de l'arbre
    nodes = []
    edges = []
    root_ids = []
    counter = 0

    def process_node(data, parent_id=None, route_number=1):
        nonlocal counter

        if not isinstance(data, dict):
            return None

        counter += 1

        node_type = data.get("type", "unknown")
        node_id = f"{node_type}_{counter}"

        # Informations communes
        node = {
            "id": node_id,
            "type": node_type,
            "smiles": data.get("smiles"),
            "in_stock": data.get("in_stock"),
            "route_number": route_number
        }

        # Informations propres aux molécules
        if node_type == "mol":
            node["is_chemical"] = data.get("is_chemical")
            node["is_solved"] = data.get("metadata", {}).get(
                "is_solved"
            )
            node["scores"] = data.get("scores", {})

        # Informations propres aux réactions
        elif node_type == "reaction":
            node["is_reaction"] = data.get("is_reaction")
            node["metadata"] = data.get("metadata", {})

        nodes.append(node)

        # Créer la relation avec le parent
        if parent_id is not None:
            edges.append({
                "source": parent_id,
                "target": node_id
            })

        # Traiter récursivement les enfants
        children = data.get("children", [])

        if isinstance(children, list):
            for child in children:
                process_node(child, node_id, route_number)

        return node_id

    # Construire chaque route candidate
    for index, route in enumerate(routes, start=1):
        root_id = process_node(route, route_number=index)

        if root_id:
            root_ids.append(root_id)

    # Identifier les feuilles de l'arbre
    nodes_with_children = {
        edge["source"] for edge in edges
    }

    leaves = [
        node for node in nodes
        if node["id"] not in nodes_with_children
        and node["type"] == "mol"
    ]

    available_leaves = [
        node for node in leaves
        if node.get("in_stock") is True
    ]

    # Statistiques générales
    statistics = {
        "number_of_routes": len(root_ids),
        "number_of_nodes": len(nodes),
        "number_of_molecules": sum(
            node["type"] == "mol" for node in nodes
        ),
        "number_of_reactions": sum(
            node["type"] == "reaction" for node in nodes
        ),
        "number_of_leaves": len(leaves),
        "number_of_available_leaves": len(available_leaves)
    }

    target = retrosynthesis_result.get("target", {})

    return {
        "status": "success",
        "target_smiles": target.get("canonical_smiles"),
        "roots": root_ids,
        "nodes": nodes,
        "edges": edges,
        "leaves": leaves,
        "statistics": statistics
    }


if __name__ == "__main__":

    import json
    from .retrosynthesis import analyze_retrosynthesis

    result = analyze_retrosynthesis("CCO")
    tree = build_reaction_tree(result)

    print(json.dumps(tree, indent=4, ensure_ascii=False))
