
import json
import subprocess
from pathlib import Path

from chemistry_engine.molecule_parser import parse_molecule


# Chemins du projet
PROJECT_ROOT = Path(__file__).resolve().parents[1]

AIZYNTH_PYTHON = (
    Path(r"C:\Users\HP\anaconda3\envs\aizynth_env")
    / "Scripts"
    / "aizynthcli.exe"
)

CONFIG_FILE = PROJECT_ROOT / "aizynth_data" / "config.yml"
RESULTS_DIR = PROJECT_ROOT / "results"


def analyze_retrosynthesis(smiles: str, timeout: int = 300) -> dict:
    """
    Lance une analyse rétrosynthétique avec AiZynthFinder.

    Le moteur est exécuté dans son environnement Conda
    indépendant grâce à subprocess.
    """

    # 1. Valider et standardiser la molécule
    try:
        molecule = parse_molecule(smiles)
    except ValueError as error:
        return {
            "status": "error",
            "target_smiles": smiles,
            "error": str(error)
        }

    # 2. Vérifier les fichiers nécessaires
    if not AIZYNTH_PYTHON.is_file():
        return {
            "status": "error",
            "error": "Exécutable AiZynthFinder introuvable."
        }

    if not CONFIG_FILE.is_file():
        return {
            "status": "error",
            "error": "Fichier de configuration introuvable."
        }

    # 3. Préparer le fichier de résultat
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    output_file = RESULTS_DIR / "retrosynthesis_result.json"

    # 4. Construire la commande
    command = [
        str(AIZYNTH_PYTHON),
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

    # 6. Vérifier le résultat de l'exécution
    if process.returncode != 0:
        return {
            "status": "error",
            "target_smiles": molecule["canonical_smiles"],
            "error": process.stderr or process.stdout,
            "return_code": process.returncode
        }

    # 7. Lire le JSON produit par AiZynthFinder
    try:
        with output_file.open("r", encoding="utf-8") as file:
            routes_data = json.load(file)

    except (OSError, json.JSONDecodeError) as error:
        return {
            "status": "error",
            "target_smiles": molecule["canonical_smiles"],
            "error": f"Impossible de lire le résultat JSON : {error}"
        }

    # 8. Retourner les résultats
    return {
        "status": "success",
        "target": molecule,
        "routes": routes_data,
        "output_file": str(output_file),
        "return_code": process.returncode,
        "logs": process.stdout
    }


if __name__ == "__main__":

    result = analyze_retrosynthesis("O")

    print(json.dumps(result, indent=4, ensure_ascii=False))
