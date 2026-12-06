
from rdkit import Chem
from rdkit.Chem import Descriptors, rdMolDescriptors


def parse_molecule(smiles: str) -> dict:
    """
    Analyse une molécule à partir de son SMILES.
    Retourne un dictionnaire contenant ses propriétés.
    """

    if not isinstance(smiles, str) or not smiles.strip():
        raise ValueError("Le SMILES doit être une chaîne non vide.")

    molecule = Chem.MolFromSmiles(smiles.strip())

    if molecule is None:
        raise ValueError(f"SMILES invalide : {smiles}")

    canonical_smiles = Chem.MolToSmiles(
        molecule,
        canonical=True
    )

    molecular_data = {
        "input_smiles": smiles.strip(),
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
    Retourne une réponse standardisée compatible JSON.
    """

    try:
        molecule_data = parse_molecule(smiles)

        return {
            "status": "success",
            "molecule": molecule_data,
            "error": None
        }

    except ValueError as error:

        return {
            "status": "error",
            "molecule": None,
            "error": str(error)
        }


if __name__ == "__main__":

    result = analyze_molecule("CCO")

    import json

    print(json.dumps(result, indent=4, ensure_ascii=False))
