
from .molecule_parser import analyze_molecule as parse_input
from .retrosynthesis import analyze_retrosynthesis
from .evaluator import evaluate_retrosynthesis
from .reaction_tree import build_reaction_tree


def analyze_molecule(smiles: str) -> dict:
    """
    Fonction centrale du moteur de rétrosynthèse.

    Elle valide la molécule, lance la recherche rétrosynthétique,
    évalue les routes et construit l'arbre correspondant.
    """

    # 1. Validation et analyse moléculaire
    molecule_result = parse_input(smiles)

    if not isinstance(molecule_result, dict):
        return {
            "status": "error",
            "error": "Réponse invalide du module de parsing."
        }

    if molecule_result.get("status") != "success":
        return {
            "status": "error",
            "error": molecule_result.get(
                "error", "Échec de l'analyse moléculaire."
            )
        }

    molecule = molecule_result.get("molecule")

    if not isinstance(molecule, dict):
        return {
            "status": "error",
            "error": "Informations moléculaires manquantes ou invalides."
        }

    canonical_smiles = molecule.get("canonical_smiles")

    if not isinstance(canonical_smiles, str) or not canonical_smiles:
        return {
            "status": "error",
            "molecule": molecule,
            "error": "SMILES canonique manquant ou invalide."
        }

    # 2. Recherche rétrosynthétique
    retrosynthesis_result = analyze_retrosynthesis(canonical_smiles)

    if not isinstance(retrosynthesis_result, dict):
        return {
            "status": "error",
            "molecule": molecule,
            "error": "Réponse invalide du moteur rétrosynthétique."
        }

    if retrosynthesis_result.get("status") != "success":
        return {
            "status": "error",
            "molecule": molecule,
            "retrosynthesis": retrosynthesis_result,
            "error": retrosynthesis_result.get(
                "error", "Échec de l'analyse rétrosynthétique."
            )
        }

    # 3. Évaluation des résultats
    evaluation = evaluate_retrosynthesis(retrosynthesis_result)

    if not isinstance(evaluation, dict):
        return {
            "status": "error",
            "molecule": molecule,
            "retrosynthesis": retrosynthesis_result,
            "error": "Réponse invalide du module d'évaluation."
        }

    if evaluation.get("status") != "success":
        return {
            "status": "error",
            "molecule": molecule,
            "retrosynthesis": retrosynthesis_result,
            "evaluation": evaluation,
            "error": evaluation.get(
                "error", "Échec de l'évaluation des routes."
            )
        }

    # 4. Construction de l'arbre rétrosynthétique
    reaction_tree = build_reaction_tree(retrosynthesis_result)

    if not isinstance(reaction_tree, dict):
        return {
            "status": "error",
            "molecule": molecule,
            "retrosynthesis": retrosynthesis_result,
            "evaluation": evaluation,
            "error": "Réponse invalide du module de construction de l'arbre."
        }

    if reaction_tree.get("status") != "success":
        return {
            "status": "error",
            "molecule": molecule,
            "retrosynthesis": retrosynthesis_result,
            "evaluation": evaluation,
            "reaction_tree": reaction_tree,
            "error": reaction_tree.get(
                "error", "Échec de la construction de l'arbre."
            )
        }

    # 5. Résultat global
    return {
        "status": "success",
        "molecule": molecule,
        "retrosynthesis": {
            "is_solved": retrosynthesis_result.get("is_solved"),
            "statistics": retrosynthesis_result.get("statistics"),
            "routes": retrosynthesis_result.get("routes"),
            "output_file": retrosynthesis_result.get("output_file"),
            "config_file": retrosynthesis_result.get("config_file"),
            "run_id": retrosynthesis_result.get("run_id")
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
