
from typing import TypedDict, List
from langgraph.graph import StateGraph

class AgentState(TypedDict):
    value: List[int]
    name: str
    result: int

def process_node(state: AgentState) -> dict:
    """리스트의 합을 계산하는 노드입니다."""
    total = sum(state["value"])    
    return {"result": total}

graph = StateGraph(AgentState)
graph.add_node("process", process_node)
graph.set_entry_point("process")    
graph.set_finish_point("process")
graph = graph.compile()

if __name__ == "__main__":
    result = graph.invoke({"value": [1, 2, 3], "name": "Test", "result": 0})
    print(result)
    