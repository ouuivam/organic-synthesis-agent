
from rdkit import Chem
from rdkit.Chem import Descriptors, rdMolDescriptors


def parse_molecule(smiles: str) -> dict:
    """
    Analyse et standardise une molécule à partir de son SMILES.

    Returns:
        dict: Informations moléculaires standardisées.

    Raises:
        TypeError: Si l'entrée n'est pas une chaîne.
        ValueError: Si le SMILES est vide ou invalide.
    """

    # 1. Vérification du type
    if not isinstance(smiles, str):
        raise TypeError("Le SMILES doit être une chaîne de caractères.")

    # 2. Vérification de la chaîne vide
    smiles = smiles.strip()

    if not smiles:
        raise ValueError("Le SMILES doit être une chaîne non vide.")

    # 3. Analyse avec RDKit
    molecule = Chem.MolFromSmiles(smiles)

    if molecule is None:
        raise ValueError(f"SMILES invalide : {smiles}")

    # 4. Standardisation du SMILES
    canonical_smiles = Chem.MolToSmiles(
        molecule,
        canonical=True
    )

    # 5. Extraction des propriétés moléculaires
    molecular_data = {
        "input_smiles": smiles,
        "canonical_smiles": canonical_smiles,
        "formula": rdMolDescriptors.CalcMolFormula(molecule),
        "molecular_weight": round(Descriptors.MolWt(molecule), 3),
        "number_of_atoms": molecule.GetNumAtoms(),
        "number_of_bonds": molecule.GetNumBonds(),
        "logP": round(Descriptors.MolLogP(molecule), 3),
        "tpsa": round(Descriptors.TPSA(molecule), 3)
    }

    return molecular_data


def analyze_molecule(smiles: str) -> dict:
    """
    Interface principale du module de parsing.

    Retourne un résultat structuré avec status, molecule et error.
    """

    try:
        molecule_data = parse_molecule(smiles)

        return {
            "status": "success",
            "molecule": molecule_data,
            "error": None
        }

    except (ValueError, TypeError) as error:

        return {
            "status": "error",
            "molecule": None,
            "error": str(error)
        }
