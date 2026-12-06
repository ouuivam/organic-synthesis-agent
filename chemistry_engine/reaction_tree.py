def build_reaction_tree(retrosynthesis_result: dict) -> dict:
    """
    Construit un arbre rétrosynthétique à partir des résultats
    fournis par AiZynthFinder.

    Chaque route candidate est représentée par une branche.
    La construction est itérative afin d'éviter les récursions profondes.
    """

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

    nodes = []
    edges = []
    root_ids = []
    warnings = []

    counter = 0
    visited_objects = set()

    # Construire chaque route de manière itérative
    for route_number, route in enumerate(routes, start=1):

        if not isinstance(route, dict):
            warnings.append(
                f"La route {route_number} est invalide et a été ignorée."
            )
            continue

        stack = [(route, None)]
        route_root_id = None

        while stack:

            data, parent_id = stack.pop()

            if not isinstance(data, dict):
                warnings.append(
                    f"Un nœud invalide a été ignoré dans la route {route_number}."
                )
                continue

            # Éviter de traiter plusieurs fois le même objet
            object_id = id(data)

            if object_id in visited_objects:
                warnings.append(
                    f"Un nœud déjà traité a été ignoré dans la route {route_number}."
                )
                continue

            visited_objects.add(object_id)

            counter += 1

            node_type = data.get("type", "unknown")

            if not isinstance(node_type, str):
                node_type = "unknown"
                warnings.append(
                    f"Type de nœud invalide dans la route {route_number}."
                )

            node_id = f"{node_type}_{counter}"

            node = {
                "id": node_id,
                "type": node_type,
                "smiles": data.get("smiles"),
                "in_stock": data.get("in_stock"),
                "route_number": route_number
            }

            # Informations propres aux molécules
            if node_type == "mol":

                metadata = data.get("metadata", {})
                scores = data.get("scores", {})

                if not isinstance(metadata, dict):
                    metadata = {}
                    warnings.append(
                        f"Metadata invalide pour le nœud {node_id}."
                    )

                if not isinstance(scores, dict):
                    scores = {}
                    warnings.append(
                        f"Scores invalides pour le nœud {node_id}."
                    )

                node["is_chemical"] = data.get("is_chemical")
                node["is_solved"] = metadata.get("is_solved")
                node["scores"] = scores

            # Informations propres aux réactions
            elif node_type == "reaction":

                metadata = data.get("metadata", {})

                if not isinstance(metadata, dict):
                    metadata = {}
                    warnings.append(
                        f"Metadata invalide pour le nœud {node_id}."
                    )

                node["is_reaction"] = data.get("is_reaction")
                node["metadata"] = metadata

            else:
                warnings.append(
                    f"Type de nœud inconnu : {node_type}."
                )

            nodes.append(node)

            # Identifier la racine de la route
            if parent_id is None:
                route_root_id = node_id
            else:
                edges.append({
                    "source": parent_id,
                    "target": node_id
                })

            # Récupérer les enfants
            children = data.get("children", [])

            if not isinstance(children, list):
                warnings.append(
                    f"Liste des enfants invalide pour le nœud {node_id}."
                )
                children = []

            # Inverser les enfants pour conserver leur ordre initial
            for child in reversed(children):
                stack.append((child, node_id))

        if route_root_id is not None:
            root_ids.append(route_root_id)

    if not root_ids:
        return {
            "status": "error",
            "error": "Aucune route valide n'a pu être construite."
        }

    # Identifier les nœuds ayant des enfants
    nodes_with_children = {
        edge["source"] for edge in edges
    }

    # Identifier les feuilles moléculaires
    leaves = [
        node for node in nodes
        if node["id"] not in nodes_with_children
        and node["type"] == "mol"
    ]

    # Classer les feuilles selon leur disponibilité
    available_leaves = [
        node for node in leaves
        if node.get("in_stock") is True
    ]

    unavailable_leaves = [
        node for node in leaves
        if node.get("in_stock") is False
    ]

    unknown_leaves = [
        node for node in leaves
        if node.get("in_stock") not in (True, False)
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
        "number_of_available_leaves": len(available_leaves),
        "number_of_unavailable_leaves": len(unavailable_leaves),
        "number_of_unknown_stock_leaves": len(unknown_leaves)
    }

    target = retrosynthesis_result.get("target", {})

    if not isinstance(target, dict):
        target = {}

    return {
        "status": "success",
        "target_smiles": target.get("canonical_smiles"),
        "roots": root_ids,
        "nodes": nodes,
        "edges": edges,
        "leaves": leaves,
        "available_leaves": available_leaves,
        "unavailable_leaves": unavailable_leaves,
        "unknown_leaves": unknown_leaves,
        "statistics": statistics,
        "data_quality": {
            "number_of_warnings": len(warnings),
            "warnings": warnings
        }
    }


if __name__ == "__main__":

    import json
    from .retrosynthesis import analyze_retrosynthesis

    result = analyze_retrosynthesis("CCO")
    tree = build_reaction_tree(result)

    print(json.dumps(tree, indent=4, ensure_ascii=False))