
import json
import os
import re
import subprocess
import sys
from pathlib import Path

from chemistry_engine.molecule_parser import parse_molecule


# Chemins principaux du projet
PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "aizynth_data"
RESULTS_DIR = PROJECT_ROOT / "results"

# Exécutable AiZynthFinder
AIZYNTH_EXE = Path(
    os.environ["AIZYNTH_EXE"]
    if os.environ.get("AIZYNTH_EXE")
    else Path(sys.executable).parent / "aizynthcli.exe"
)


def prepare_aizynth_config() -> Path:
    """Génère une configuration AiZynthFinder adaptée à l'ordinateur."""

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

    runtime_config = RESULTS_DIR / "aizynth_runtime_config.yml"
    runtime_config.write_text(config_content, encoding="utf-8")

    return runtime_config


def extract_statistics(logs: str) -> dict:
    statistics = {}

    patterns = {
        "is_solved": (
            r"is solved:\s*(True|False)",
            lambda value: value == "True"
        ),
        "number_of_routes": (r"number of routes:\s*(\d+)", int),
        "number_of_solved_routes": (
            r"number of solved routes:\s*(\d+)", int
        ),
        "number_of_steps": (r"number of steps:\s*(\d+)", int),
        "search_time": (r"search time:\s*([\d.]+)", float),
        "top_score": (r"top score:\s*([\d.]+)", float)
    }

    for key, (pattern, converter) in patterns.items():
        match = re.search(pattern, logs, re.IGNORECASE)
        if match:
            statistics[key] = converter(match.group(1))

    return statistics


def analyze_retrosynthesis(smiles: str, timeout: int = 300) -> dict:
    try:
        molecule = parse_molecule(smiles)
    except ValueError as error:
        return {
            "status": "error",
            "target_smiles": smiles,
            "error": str(error)
        }

    if not AIZYNTH_EXE.is_file():
        return {
            "status": "error",
            "error": (
                "Exécutable AiZynthFinder introuvable. "
                "Vérifiez AIZYNTH_EXE ou l'environnement Python actif."
            )
        }

    try:
        config_file = prepare_aizynth_config()
    except (FileNotFoundError, OSError) as error:
        return {
            "status": "error",
            "target_smiles": molecule["canonical_smiles"],
            "error": str(error)
        }

    output_file = RESULTS_DIR / "retrosynthesis_result.json"

    command = [
        str(AIZYNTH_EXE),
        "--config", str(config_file),
        "--smiles", molecule["canonical_smiles"],
        "--output", str(output_file)
    ]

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

    if process.returncode != 0:
        return {
            "status": "error",
            "target_smiles": molecule["canonical_smiles"],
            "error": logs,
            "return_code": process.returncode
        }

    try:
        with output_file.open("r", encoding="utf-8") as file:
            routes_data = json.load(file)
    except (OSError, json.JSONDecodeError) as error:
        return {
            "status": "error",
            "target_smiles": molecule["canonical_smiles"],
            "error": f"Impossible de lire le résultat JSON : {error}"
        }

    statistics = extract_statistics(logs)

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
    result = analyze_retrosynthesis("CCO")
    print(json.dumps(result, indent=4, ensure_ascii=False))
