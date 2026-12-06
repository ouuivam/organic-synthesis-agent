from typing import TypedDict, Optional

class AgentState(TypedDict, total=False):
    smiles: str
    result: Optional[dict]
    error: Optional[str]
    molecule_report: str
    planning_report: str
    evaluation_report: str
    visualization_path: str
    final_report: str
    molecule_source: str
    planning_source: str
    evaluation_source: str