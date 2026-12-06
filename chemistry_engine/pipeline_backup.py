
from .molecule_parser import analyze_molecule as parse_input
from .retrosynthesis import analyze_retrosynthesis
from .evaluator import evaluate_retrosynthesis
from .reaction_tree import build_reaction_tree


def analyze_molecule(smiles: str) -> dict:
    """
    Fonction centrale du moteur de rétrosynthèse.

    Analyse une molécule, recherche des routes candidates,
    évalue les résultats et construit l'arbre rétrosynthétique.
    """

    # 1. Analyser et valider la molécule
    molecule_result = parse_input(smiles)

    if molecule_result["status"] != "success":
        return {
            "status": "error",
            "error": molecule_result["error"]
        }

    # 2. Effectuer l'analyse rétrosynthétique
    retrosynthesis_result = analyze_retrosynthesis(
        molecule_result["molecule"]["canonical_smiles"]
    )

    if retrosynthesis_result["status"] != "success":
        return {
            "status": "error",
            "molecule": molecule_result["molecule"],
            "error": retrosynthesis_result.get(
                "error", "Échec de l'analyse rétrosynthétique."
            )
        }

    # 3. Évaluer les résultats
    evaluation = evaluate_retrosynthesis(
        retrosynthesis_result
    )

    # 4. Construire l'arbre rétrosynthétique
    reaction_tree = build_reaction_tree(
        retrosynthesis_result
    )

    if evaluation["status"] != "success":
        return {
            "status": "error",
            "molecule": molecule_result["molecule"],
            "error": evaluation.get("error")
        }

    if reaction_tree["status"] != "success":
        return {
            "status": "error",
            "molecule": molecule_result["molecule"],
            "error": reaction_tree.get("error")
        }

    # 5. Retourner le résultat global
    return {
        "status": "success",
        "molecule": molecule_result["molecule"],
        "retrosynthesis": {
            "is_solved": retrosynthesis_result.get("is_solved"),
            "statistics": retrosynthesis_result.get("statistics"),
            "routes": retrosynthesis_result.get("routes"),
            "output_file": retrosynthesis_result.get("output_file")
        },
        "evaluation": evaluation,
        "reaction_tree": reaction_tree
    }


if __name__ == "__main__":
    import json

    result = analyze_molecule("CCO")

    print(json.dumps(
        result,
        indent=4,
        ensure_ascii=False
    ))
