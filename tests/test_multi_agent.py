from multi_agent_system.graph import run

def test_valid_molecule():
    out = run("CCO")
    assert out.get("error") is None
    assert "Rapport d'analyse" in out["final_report"]
    assert out["visualization_path"].endswith(".png")

def test_invalid_molecule():
    out = run("XYZ123")
    assert out["error"]
    assert "Analyse impossible" in out["final_report"]

