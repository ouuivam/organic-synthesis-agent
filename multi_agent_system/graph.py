from langgraph.graph import StateGraph, END
from .state import AgentState
from .agents import (coordinator, molecule_agent, planning_agent,
                     evaluation_agent, visualization_agent, report_agent, error_agent)

def route_after_coordinator(state):
    return "error" if state.get("error") else "ok"

def build_graph():
    g = StateGraph(AgentState)
    g.add_node("coordinator", coordinator)
    g.add_node("molecule", molecule_agent)
    g.add_node("planning", planning_agent)
    g.add_node("evaluation", evaluation_agent)
    g.add_node("visualization", visualization_agent)
    g.add_node("report", report_agent)
    g.add_node("error", error_agent)

    g.set_entry_point("coordinator")
    g.add_conditional_edges("coordinator", route_after_coordinator,
                            {"ok": "molecule", "error": "error"})
    g.add_edge("molecule", "planning")
    g.add_edge("planning", "evaluation")
    g.add_edge("evaluation", "visualization")
    g.add_edge("visualization", "report")
    g.add_edge("report", END)
    g.add_edge("error", END)
    return g.compile()

def run(smiles: str) -> dict:
    return build_graph().invoke({"smiles": smiles})

def run_stream(smiles: str):
    """Génère (nom_du_noeud, mise_à_jour) à chaque agent terminé."""
    for chunk in build_graph().stream({"smiles": smiles}, stream_mode="updates"):
        for node, update in chunk.items():
            yield node, (update or {})

if __name__ == "__main__":
    import sys
    out = run(sys.argv[1] if len(sys.argv) > 1 else "CCO")
    print(out["final_report"])