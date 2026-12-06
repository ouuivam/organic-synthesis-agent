
from chemistry_engine.reaction_tree import build_reaction_tree


def sample_result():
    return {
        "status": "success",
        "target": {"canonical_smiles": "CCO"},
        "routes": [
            {
                "type": "mol",
                "smiles": "CCO",
                "in_stock": False,
                "children": [
                    {
                        "type": "reaction",
                        "children": [
                            {
                                "type": "mol",
                                "smiles": "CC",
                                "in_stock": True,
                                "children": []
                            },
                            {
                                "type": "mol",
                                "smiles": "O",
                                "in_stock": True,
                                "children": []
                            }
                        ]
                    }
                ]
            }
        ]
    }


def test_tree_success():
    result = build_reaction_tree(sample_result())

    assert result["status"] == "success"
    assert result["target_smiles"] == "CCO"


def test_tree_nodes():
    result = build_reaction_tree(sample_result())

    assert result["statistics"]["number_of_nodes"] == 4
    assert result["statistics"]["number_of_molecules"] == 3
    assert result["statistics"]["number_of_reactions"] == 1


def test_tree_edges():
    result = build_reaction_tree(sample_result())

    assert len(result["edges"]) == 3


def test_tree_leaves():
    result = build_reaction_tree(sample_result())

    assert len(result["leaves"]) == 2
    assert result["statistics"]["number_of_available_leaves"] == 2


def test_tree_invalid_input():
    result = build_reaction_tree("invalid")

    assert result["status"] == "error"


def test_tree_empty_routes():
    result = build_reaction_tree({
        "status": "success",
        "routes": []
    })

    assert result["status"] == "error"
