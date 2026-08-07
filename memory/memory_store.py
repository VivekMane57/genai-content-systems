 
# =====================================================================
# memory/memory_store.py
# =====================================================================
import os
import json
from typing import Dict, Any
 
MEMORY_FILE = os.path.join(os.path.dirname(__file__), "failure_patterns.json")
 
 
def load_memory() -> Dict[str, Any]:
    if not os.path.exists(MEMORY_FILE):
        return {}
    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}
 
 
def save_memory(data: Dict[str, Any]) -> None:
    os.makedirs(os.path.dirname(MEMORY_FILE), exist_ok=True)
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
 
 
def get_failure_hints_for_topic(topic: str) -> str:
    memory = load_memory()
    topic_key = topic.strip().lower()
 
    matched_reasons = []
    for stored_topic, failures in memory.items():
        if stored_topic.lower() in topic_key or topic_key in stored_topic.lower():
            matched_reasons.extend(failures)
 
    if not matched_reasons:
        return ""
 
    unique_reasons = list(dict.fromkeys(matched_reasons))  # preserves order, unlike set()
    return "\n".join([f"- {reason}" for reason in unique_reasons[:5]])
 
 
def record_failures(topic: str, eval_result: Dict[str, Any]) -> None:
    # Safety net: never record a system error even if this function
    # is called directly from somewhere else in the future.
    if eval_result.get("is_system_error"):
        return
 
    summary = eval_result.get("failed_checkpoints_summary", "")
    if not summary:
        return
 
    memory = load_memory()
    topic_key = topic.strip()
 
    if topic_key not in memory:
        memory[topic_key] = []
 
    if summary not in memory[topic_key]:
        memory[topic_key].append(summary)
 
    save_memory(memory)