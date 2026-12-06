
import json
import os
import re
import subprocess
import sys
import uuid
from pathlib import Path
from chemistry_engine.paths import find_aizynth_exe

from chemistry_engine.molecule_parser import parse_molecule


# --------------------------------------------------
# 1. Configuration des chemins
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "aizynth_data"
RESULTS_DIR = PROJECT_ROOT / "results"



AIZYNTH_EXE = find_aizynth_exe()


# --------------------------------------------------
# 2. Préparation de la configuration AiZynthFinder
# --------------------------------------------------

def prepare_aizynth_config(run_id: str = None) -> Path:
    """
    Génère un fichier de configuration propre à chaque analyse.
    """

    if run_id is None:
        run_id = uuid.uuid4().hex

    required_files = [
        "uspto_model.onnx",
        "uspto_templates.csv.gz",
        "uspto_ringbreaker_model.onnx",
        "uspto_ringbreaker_templates.csv.gz",
        "uspto_filter_model.onnx",
        "zinc_stock.hdf5"
    ]

    missing_files = [
        filename for filename in required_files
        if not (DATA_DIR / filename).is_file()
    ]

    if missing_files:
        raise FileNotFoundError(
            "Fichiers AiZynthFinder manquants : "
            + ", ".join(missing_files)
        )

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    def path_for(filename):
        return (DATA_DIR / filename).resolve().as_posix()

    config_content = f"""
expansion:
  uspto:
    - "{path_for('uspto_model.onnx')}"
    - "{path_for('uspto_templates.csv.gz')}"
  ringbreaker:
    - "{path_for('uspto_ringbreaker_model.onnx')}"
    - "{path_for('uspto_ringbreaker_templates.csv.gz')}"

filter:
  uspto: "{path_for('uspto_filter_model.onnx')}"

stock:
  zinc: "{path_for('zinc_stock.hdf5')}"
"""

    runtime_config = RESULTS_DIR / f"aizynth_config_{run_id}.yml"
    runtime_config.write_text(config_content, encoding="utf-8")

    return runtime_config


# --------------------------------------------------
# 3. Extraction des statistiques depuis les logs
# --------------------------------------------------

def extract_statistics(logs: str) -> dict:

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


# --------------------------------------------------
# 4. Analyse rétrosynthétique
# --------------------------------------------------

def analyze_retrosynthesis(smiles: str, timeout: int = 300) -> dict:
    """
    Lance AiZynthFinder et retourne les routes rétrosynthétiques.

    Chaque analyse utilise des fichiers distincts afin d'éviter
    les conflits entre plusieurs exécutions simultanées.
    """

    # Validation de la molécule
    try:
        molecule = parse_molecule(smiles)

    except (ValueError, TypeError) as error:
        return {
            "status": "error",
            "target_smiles": smiles,
            "error": str(error)
        }

    # Vérification de l'exécutable
    if not AIZYNTH_EXE.is_file():
        return {
            "status": "error",
            "target_smiles": molecule["canonical_smiles"],
            "error": (
                "Exécutable AiZynthFinder introuvable. "
                "Vérifiez AIZYNTH_EXE ou l'environnement Python actif."
            )
        }

    # Identifiant unique pour cette analyse
    run_id = uuid.uuid4().hex

    # Configuration propre à cette analyse
    try:
        config_file = prepare_aizynth_config(run_id)

    except (FileNotFoundError, OSError) as error:
        return {
            "status": "error",
            "target_smiles": molecule["canonical_smiles"],
            "error": str(error)
        }

    # Fichier de résultat propre à cette analyse
    output_file = RESULTS_DIR / f"retrosynthesis_result_{run_id}.json"

    command = [
        str(AIZYNTH_EXE),
        "--config", str(config_file),
        "--smiles", molecule["canonical_smiles"],
        "--output", str(output_file)
    ]

    # Exécution d'AiZynthFinder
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

    logs = process.stdout + "\n" + process.stderr

    # Vérification du code de retour
    if process.returncode != 0:
        return {
            "status": "error",
            "target_smiles": molecule["canonical_smiles"],
            "error": logs,
            "return_code": process.returncode
        }

    # Lecture du résultat JSON
    try:
        with output_file.open("r", encoding="utf-8") as file:
            routes_data = json.load(file)

    except (OSError, json.JSONDecodeError) as error:
        return {
            "status": "error",
            "target_smiles": molecule["canonical_smiles"],
            "error": f"Impossible de lire le résultat JSON : {error}"
        }

    # Extraction des statistiques
    statistics = extract_statistics(logs)

    return {
        "status": "success",
        "target": molecule,
        "is_solved": statistics.get("is_solved"),
        "statistics": statistics,
        "routes": routes_data,
        "output_file": str(output_file),
        "config_file": str(config_file),
        "run_id": run_id,
        "return_code": process.returncode,
        "logs": logs
    }


# --------------------------------------------------
# 5. Test direct du module
# --------------------------------------------------

if __name__ == "__main__":

    result = analyze_retrosynthesis("CCO")

    print(json.dumps(
        result,
        indent=4,
        ensure_ascii=False
    ))
