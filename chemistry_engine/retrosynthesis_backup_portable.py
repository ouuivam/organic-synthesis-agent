
import json
import re
import subprocess
from pathlib import Path

from chemistry_engine.molecule_parser import parse_molecule


# Chemins du projet
PROJECT_ROOT = Path(__file__).resolve().parents[1]

AIZYNTH_EXE = (
    Path(r"C:\Users\HP\anaconda3\envs\aizynth_env")
    / "Scripts"
    / "aizynthcli.exe"
)

CONFIG_FILE = PROJECT_ROOT / "aizynth_data" / "config.yml"
RESULTS_DIR = PROJECT_ROOT / "results"


def extract_statistics(logs: str) -> dict:
    """
    Extrait les statistiques de recherche depuis les logs AiZynthFinder.
    """

    statistics = {}

    patterns = {
        "is_solved": (
            r"is solved:\s*(True|False)",
            lambda value: value == "True"
        ),
        "number_of_routes": (
            r"number of routes:\s*(\d+)",
            int
        ),
        "number_of_solved_routes": (
            r"number of solved routes:\s*(\d+)",
            int
        ),
        "number_of_steps": (
            r"number of steps:\s*(\d+)",
            int
        ),
        "search_time": (
            r"search time:\s*([\d.]+)",
            float
        ),
        "top_score": (
            r"top score:\s*([\d.]+)",
            float
        )
    }

    for key, (pattern, converter) in patterns.items():
        match = re.search(pattern, logs, re.IGNORECASE)

        if match:
            statistics[key] = converter(match.group(1))

    return statistics


def analyze_retrosynthesis(smiles: str, timeout: int = 300) -> dict:
    """
    Lance AiZynthFinder et retourne les résultats de rétrosynthèse.
    """

    # 1. Valider la molécule avec RDKit
    try:
        molecule = parse_molecule(smiles)

    except ValueError as error:
        return {
            "status": "error",
            "target_smiles": smiles,
            "error": str(error)
        }

    # 2. Vérifier les fichiers nécessaires
    if not AIZYNTH_EXE.is_file():
        return {
            "status": "error",
            "error": "Exécutable AiZynthFinder introuvable."
        }

    if not CONFIG_FILE.is_file():
        return {
            "status": "error",
            "error": "Fichier de configuration introuvable."
        }

    # 3. Préparer le dossier de résultats
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    output_file = RESULTS_DIR / "retrosynthesis_result.json"

    # 4. Construire la commande
    command = [
        str(AIZYNTH_EXE),
        "--config", str(CONFIG_FILE),
        "--smiles", molecule["canonical_smiles"],
        "--output", str(output_file)
    ]

    # 5. Exécuter AiZynthFinder
    try:
        process = subprocess.run(
            command,
            cwd=str(PROJECT_ROOT),
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False
        )

    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "target_smiles": molecule["canonical_smiles"],
            "error": "Délai maximal de recherche dépassé."
        }

    except OSError as error:
        return {
            "status": "error",
            "target_smiles": molecule["canonical_smiles"],
            "error": str(error)
        }

    # 6. Vérifier l'exécution
    logs = process.stdout + "\n" + process.stderr

    if process.returncode != 0:
        return {
            "status": "error",
            "target_smiles": molecule["canonical_smiles"],
            "error": logs,
            "return_code": process.returncode
        }

    # 7. Lire le résultat JSON
    try:
        with output_file.open("r", encoding="utf-8") as file:
            routes_data = json.load(file)

    except (OSError, json.JSONDecodeError) as error:
        return {
            "status": "error",
            "target_smiles": molecule["canonical_smiles"],
            "error": f"Impossible de lire le résultat JSON : {error}"
        }

    # 8. Extraire les statistiques
    statistics = extract_statistics(logs)

    # 9. Retourner les résultats
    return {
        "status": "success",
        "target": molecule,
        "is_solved": statistics.get("is_solved"),
        "statistics": statistics,
        "routes": routes_data,
        "output_file": str(output_file),
        "return_code": process.returncode,
        "logs": logs
    }


if __name__ == "__main__":

    result = analyze_retrosynthesis("O")

    print(json.dumps(result, indent=4, ensure_ascii=False))
