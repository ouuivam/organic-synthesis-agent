
from chemistry_engine import pipeline


def test_pipeline_success(monkeypatch):
    """Vérifie le fonctionnement complet du pipeline."""

    monkeypatch.setattr(
        pipeline,
        "parse_input",
        lambda smiles: {
            "status": "success",
            "molecule": {"canonical_smiles": "CCO"}
        }
    )

    monkeypatch.setattr(
        pipeline,
        "analyze_retrosynthesis",
        lambda smiles: {
            "status": "success",
            "target": {"canonical_smiles": "CCO"},
            "is_solved": True,
            "statistics": {},
            "routes": [],
            "output_file": "results/test.json"
        }
    )

    monkeypatch.setattr(
        pipeline,
        "evaluate_retrosynthesis",
        lambda result: {"status": "success"}
    )

    monkeypatch.setattr(
        pipeline,
        "build_reaction_tree",
        lambda result: {"status": "success"}
    )

    result = pipeline.analyze_molecule("CCO")

    assert result["status"] == "success"
    assert result["molecule"]["canonical_smiles"] == "CCO"
    assert "retrosynthesis" in result
    assert "evaluation" in result
    assert "reaction_tree" in result


def test_pipeline_invalid_smiles(monkeypatch):
    """Vérifie la gestion d'un SMILES invalide."""

    monkeypatch.setattr(
        pipeline,
        "parse_input",
        lambda smiles: {
            "status": "error",
            "error": "SMILES invalide"
        }
    )

    result = pipeline.analyze_molecule("INVALID")

    assert result["status"] == "error"
    assert result["error"] == "SMILES invalide"


def test_pipeline_retrosynthesis_failure(monkeypatch):
    """Vérifie la gestion d'un échec de rétrosynthèse."""

    monkeypatch.setattr(
        pipeline,
        "parse_input",
        lambda smiles: {
            "status": "success",
            "molecule": {"canonical_smiles": "CCO"}
        }
    )

    monkeypatch.setattr(
        pipeline,
        "analyze_retrosynthesis",
        lambda smiles: {
            "status": "error",
            "error": "Erreur AiZynthFinder"
        }
    )

    result = pipeline.analyze_molecule("CCO")

    assert result["status"] == "error"
    assert result["error"] == "Erreur AiZynthFinder"


def test_pipeline_evaluation_failure(monkeypatch):
    """Vérifie la gestion d'une erreur d'évaluation."""

    monkeypatch.setattr(
        pipeline,
        "parse_input",
        lambda smiles: {
            "status": "success",
            "molecule": {"canonical_smiles": "CCO"}
        }
    )

    monkeypatch.setattr(
        pipeline,
        "analyze_retrosynthesis",
        lambda smiles: {
            "status": "success",
            "target": {"canonical_smiles": "CCO"},
            "statistics": {},
            "routes": []
        }
    )

    monkeypatch.setattr(
        pipeline,
        "evaluate_retrosynthesis",
        lambda result: {
            "status": "error",
            "error": "Erreur évaluation"
        }
    )

    result = pipeline.analyze_molecule("CCO")

    assert result["status"] == "error"
    assert result["error"] == "Erreur évaluation"
