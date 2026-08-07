# =====================================================================
# main.py  (updated — added --force-fail-once flag)
# =====================================================================
import os
import json
import argparse
import re
from graph.build_graph import run_pipeline
 
def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    return re.sub(r'[\s_-]+', '_', text)
 
def main():
    parser = argparse.ArgumentParser(description="Self-Evaluating Lesson Content Generator")
    parser.add_argument("--topic", type=str, required=True, help="Topic for the lesson")
    parser.add_argument(
        "--force-fail-once",
        action="store_true",
        help="DEMO/VIDEO ONLY: deliberately generate a bad first attempt "
             "(jargon-heavy, no examples) so the evaluator fails it and the "
             "regenerate loop triggers. Never use this for real submissions."
    )
    args = parser.parse_args()
 
    topic = args.topic
    print(f"\n==================================================")
    print(f" Starting Agentic Pipeline for Topic: '{topic}'")
    if args.force_fail_once:
        print(f" [DEMO MODE] Forcing a deliberately bad first attempt")
    print(f"==================================================\n")
 
    final_state = run_pipeline(topic, force_fail_once=args.force_fail_once)
 
    outputs_dir = os.path.join(os.path.dirname(__file__), "outputs")
    os.makedirs(outputs_dir, exist_ok=True)
 
    topic_slug = slugify(topic)
    lesson_file = os.path.join(outputs_dir, f"final_lesson_{topic_slug}.md")
    log_file = os.path.join(outputs_dir, f"rejection_log_{topic_slug}.json")
 
    with open(lesson_file, "w", encoding="utf-8") as f:
        f.write(final_state["lesson_text"])
 
    log_data = {
        "topic": topic,
        "final_status": final_state["final_status"],
        "total_attempts": len(final_state["attempts_log"]),
        "attempts": final_state["attempts_log"]
    }
    with open(log_file, "w", encoding="utf-8") as f:
        json.dump(log_data, f, indent=2)
 
    print("\n--------------------------------------------------")
    print(" EXECUTION SUMMARY")
    print("--------------------------------------------------")
    print(f"Final Status   : {final_state['final_status']}")
    print(f"Total Attempts : {len(final_state['attempts_log'])}")
 
    for attempt in final_state["attempts_log"]:
        num = attempt["attempt_number"]
        res = attempt["eval_result"].get("overall_result", "UNKNOWN")
        fails = attempt["eval_result"].get("failed_checkpoints_summary", "None")
        print(f"  - Attempt {num}: {res}")
        if res == "FAIL":
            print(f"    Failure Reason: {fails}")
 
    print(f"\nSaved Final Lesson Markdown : {lesson_file}")
    print(f"Saved Rejection Log JSON    : {log_file}")
    print("==================================================\n")
 
if __name__ == "__main__":
    main()
 