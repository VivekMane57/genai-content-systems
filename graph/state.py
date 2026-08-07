from typing import TypedDict, List, Dict, Any, Optional

class LessonState(TypedDict):
    topic: str
    lesson_text: str
    eval_result: Dict[str, Any]
    retry_count: int
    attempts_log: List[Dict[str, Any]]
    final_status: str
    generation_error: Optional[str]
    force_fail_once: bool