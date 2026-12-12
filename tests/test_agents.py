from multi_agent_system.agents import (
    coordinator, molecule_agent, planning_agent, evaluation_agent
)

state = {"smiles": "CCO"}
state.update(coordinator(state))
print("ERREUR :", state["error"])
state.update(molecule_agent(state));   print("\n--- MOLÉCULE ---\n", state["molecule_report"])
state.update(planning_agent(state));   print("\n--- PLANIFICATION ---\n", state["planning_report"])
state.update(evaluation_agent(state)); print("\n--- ÉVALUATION ---\n", state["evaluation_report"])