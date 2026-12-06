
import pytest

from chemistry_engine.molecule_parser import (
    parse_molecule,
    analyze_molecule
)


def test_ethanol():
    result = parse_molecule("CCO")

    assert result["formula"] == "C2H6O"
    assert result["number_of_atoms"] == 3
    assert result["number_of_bonds"] == 2


def test_water():
    result = parse_molecule("O")

    assert result["formula"] == "H2O"
    assert result["molecular_weight"] == 18.015


def test_benzene():
    result = parse_molecule("c1ccccc1")

    assert result["formula"] == "C6H6"
    assert result["number_of_atoms"] == 6


def test_invalid_smiles():
    with pytest.raises(ValueError):
        parse_molecule("INVALID")


def test_empty_smiles():
    with pytest.raises(ValueError):
        parse_molecule("")


def test_analyze_valid_molecule():
    result = analyze_molecule("CCO")

    assert result["status"] == "success"
    assert result["molecule"]["formula"] == "C2H6O"
    assert result["error"] is None


def test_analyze_invalid_molecule():
    result = analyze_molecule("INVALID")

    assert result["status"] == "error"
    assert result["molecule"] is None
    assert result["error"] == "SMILES invalide : INVALID"


def test_analyze_empty_smiles():
    result = analyze_molecule("")

    assert result["status"] == "error"
    assert result["molecule"] is None
    assert result["error"] is not None
