
from chemistry_engine.evaluator import evaluate_retrosynthesis


def sample_result():
    return {
        "status": "success",
        "target": {"canonical_smiles": "CCO"},
        "statistics": {
            "is_solved": True,
            "number_of_solved_routes": 2,
            "number_of_steps": 1,
            "top_score": 0.95
        },
        "routes": [
            {
                "type": "mol",
                "smiles": "CCO",
                "children": [
                    {
                        "type": "reaction",
                        "children": [
                            {
                                "type": "mol",
                                "smiles": "CC(=O)O",
                                "in_stock": True,
                                "children": []
                            },
                            {
                                "type": "mol",
                                "smiles": "CCOC",
                                "in_stock": False,
                                "children": []
                            }
                        ]
                    }
                ]
            }
        ]
    }


def test_evaluator_success():
    result = evaluate_retrosynthesis(sample_result())

    assert result["status"] == "success"
    assert result["target_smiles"] == "CCO"
    assert result["completeness"]["is_solved"] is True


def test_evaluator_availability():
    result = evaluate_retrosynthesis(sample_result())

    availability = result["availability"]

    assert availability["total_terminal_molecules"] == 2
    assert availability["available_in_stock"] == 1
    assert availability["not_available_in_stock"] == 1


def test_evaluator_structural_validity():
    result = evaluate_retrosynthesis(sample_result())

    validity = result["structural_validity"]

    assert validity["is_valid"] is True
    assert validity["invalid_molecules"] == 0


def test_evaluator_invalid_input():
    result = evaluate_retrosynthesis("invalid")

    assert result["status"] == "error"


def test_evaluator_failed_retrosynthesis():
    result = evaluate_retrosynthesis({
        "status": "error"
    })

    assert result["status"] == "error"
