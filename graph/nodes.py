import os
import json
import re
from langchain_openai import AzureChatOpenAI
from config.settings import (
    AZURE_OPENAI_API_KEY,
    AZURE_OPENAI_ENDPOINT,
    AZURE_OPENAI_DEPLOYMENT_NAME,
    AZURE_OPENAI_API_VERSION,
    TEMPERATURE_GENERATION,
    TEMPERATURE_EVALUATION,
    MAX_RETRIES
)
from prompts.generator_prompt import build_generator_prompt
from prompts.evaluator_prompt import build_evaluator_prompt
from prompts.regenerator_prompt import build_regenerator_prompt
from memory.memory_store import get_failure_hints_for_topic, record_failures
from graph.state import LessonState


# DEMO-ONLY. Used only when --force-fail-once is passed, and only on the
# very first attempt, so the evaluator has a genuine reason to fail and the
# regenerate loop can be recorded end-to-end for the demo video.
_FORCE_FAIL_PROMPT_TEMPLATE = """
Write a dense technical reference note on "{topic}" strictly for expert ML
researchers who already know the field deeply.

STRICT RULES — follow all of these:
- Do NOT use any markdown headers (no ##, no bullet lists, no "Quick recap").
- Do NOT define or explain any technical term — assume the reader already
  knows terms like embeddings, vector similarity, retrieval corpus,
  cosine similarity, dense/sparse indexing, context window.
- Do NOT include any real-world analogy, story, or beginner example.
- Write it as ONE dense, jargon-heavy paragraph, 120-180 words, in a
  terse academic tone.
"""


def _clean_json_string(raw_text: str) -> str:
    cleaned = raw_text.strip()
    match = re.search(r'```(?:json)?\s*(\{.*\})\s*```', cleaned, re.DOTALL)
    if match:
        return match.group(1)
    return cleaned


def _get_llm(temperature: float) -> AzureChatOpenAI:
    return AzureChatOpenAI(
        azure_endpoint=AZURE_OPENAI_ENDPOINT,
        azure_deployment=AZURE_OPENAI_DEPLOYMENT_NAME,
        openai_api_version=AZURE_OPENAI_API_VERSION,
        api_key=AZURE_OPENAI_API_KEY,
        temperature=temperature
    )


def generate_node(state: LessonState) -> LessonState:
    topic = state["topic"]
    retry_count = state["retry_count"]

    llm = _get_llm(TEMPERATURE_GENERATION)

    if retry_count == 0:
        if state.get("force_fail_once"):
            prompt = _FORCE_FAIL_PROMPT_TEMPLATE.format(topic=topic)
            print("[DEMO MODE] Using deliberately bad prompt for attempt 1")
        else:
            past_hints = get_failure_hints_for_topic(topic)
            prompt = build_generator_prompt(topic, past_failure_hints=past_hints)
    else:
        failure_summary = state["eval_result"].get("failed_checkpoints_summary", "")
        prompt = build_regenerator_prompt(topic, state["lesson_text"], failure_summary)
        print(f"[REGENERATE] Retry {retry_count} using failure feedback")

    generation_error = None
    try:
        response = llm.invoke(prompt)
        lesson_text = response.content.strip()
    except Exception as e:
        lesson_text = ""
        generation_error = str(e)

    state["lesson_text"] = lesson_text
    state["generation_error"] = generation_error
    return state


def evaluate_node(state: LessonState) -> LessonState:
    """
    Owns ALL state transitions for this stage: eval_result, attempts_log,
    final_status, and retry_count. Nothing else (esp. not the router in
    build_graph.py) should mutate these.
    """
    lesson_text = state["lesson_text"]
    topic = state["topic"]
    retry_count = state["retry_count"]

    if state.get("generation_error"):
        eval_dict = {
            "checkpoints": [],
            "overall_result": "FAIL",
            "failed_checkpoints_summary": f"SYSTEM_ERROR during generation (not a content failure): {state['generation_error']}",
            "is_system_error": True
        }
        state["eval_result"] = eval_dict
        state["attempts_log"].append({
            "attempt_number": retry_count + 1,
            "lesson_text": lesson_text,
            "eval_result": eval_dict,
            "is_system_error": True
        })
        state["final_status"] = "FAILED_SYSTEM_ERROR"
        return state

    llm = _get_llm(TEMPERATURE_EVALUATION)
    prompt = build_evaluator_prompt(lesson_text)

    is_system_error = False
    try:
        response = llm.invoke(prompt)
        cleaned_json = _clean_json_string(response.content)
        eval_dict = json.loads(cleaned_json)
    except Exception as e:
        is_system_error = True
        eval_dict = {
            "checkpoints": [],
            "overall_result": "FAIL",
            "failed_checkpoints_summary": f"SYSTEM_ERROR (not a content failure): {str(e)}",
            "is_system_error": True
        }

    state["eval_result"] = eval_dict
    state["attempts_log"].append({
        "attempt_number": retry_count + 1,
        "lesson_text": lesson_text,
        "eval_result": eval_dict,
        "is_system_error": is_system_error
    })

    if is_system_error:
        state["final_status"] = "FAILED_SYSTEM_ERROR"
        return state

    if eval_dict.get("overall_result") == "PASS":
        state["final_status"] = "PASSED"
        return state

    record_failures(topic, eval_dict)

    if retry_count >= MAX_RETRIES:
        state["final_status"] = "SHIPPED_AFTER_MAX_RETRIES"
    else:
        state["retry_count"] = retry_count + 1

    return state