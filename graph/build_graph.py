# =====================================================================
# graph/build_graph.py  (FIXED — state mutations moved out of the router)
# =====================================================================
from langgraph.graph import StateGraph, END
from graph.state import LessonState
from graph.nodes import generate_node, evaluate_node
from config.settings import MAX_RETRIES
 
 
def _route_after_evaluate(state: LessonState) -> str:
    """
    PURE routing decision only. Does NOT mutate state — LangGraph does not
    reliably persist mutations made inside a conditional-edge function.
    All state changes (final_status, retry_count) must happen inside
    evaluate_node instead, whose returned dict IS committed.
    """
    if state.get("final_status"):
        return "end"
    return "regenerate"
 
 
def build_graph():
    graph = StateGraph(LessonState)
 
    graph.add_node("generate", generate_node)
    graph.add_node("evaluate", evaluate_node)
 
    graph.set_entry_point("generate")
    graph.add_edge("generate", "evaluate")
 
    graph.add_conditional_edges(
        "evaluate",
        _route_after_evaluate,
        {
            "end": END,
            "regenerate": "generate"
        }
    )
 
    return graph.compile()
 
 
_compiled_graph = build_graph()
 
 
def run_pipeline(topic: str, force_fail_once: bool = False) -> LessonState:
    initial_state: LessonState = {
        "topic": topic,
        "lesson_text": "",
        "eval_result": {},
        "retry_count": 0,
        "attempts_log": [],
        "final_status": "",
        "generation_error": None,
        "force_fail_once": force_fail_once,
    }
    return _compiled_graph.invoke(initial_state)
 