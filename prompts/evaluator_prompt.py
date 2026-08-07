def build_evaluator_prompt(lesson_text: str) -> str:
    return f"""You are a strict quality-control evaluator for beginner lesson content. You do NOT give partial credit. Each checkpoint below is a hard PASS or FAIL.

LESSON TO EVALUATE:
{lesson_text}

TARGET LEARNER: 12th-grade graduate from India, non-English-medium background, limited English vocabulary, zero prior technical background in this topic.

Evaluate the lesson strictly against EVERY checkpoint below:

CHECKPOINTS:
1. ACCURATE_AND_GROUNDED — All factual claims in the lesson are technically correct and nothing is invented or misleading.
2. BEGINNER_FRIENDLY_LANGUAGE — Sentences are short and use common English words. No sentence requires advanced vocabulary to parse.
3. TEACHES_BY_EXAMPLE — There is at least one concrete example that illustrates the concept in action, not just an abstract definition.
4. NO_UNEXPLAINED_JARGON — Every technical term used is explicitly defined in plain language before or at its first use.
5. COVERS_KEY_POINTS — The lesson covers what the topic is, why it matters, and how it works, in a way sufficient for a true beginner.
6. COHERENT_TEACHING_FLOW — Ideas build on each other in a logical order without jump-cutting or confusing concepts.

OUTPUT FORMAT:
Respond ONLY with a valid JSON object matching this schema exactly. Do not output any markdown formatting, extra text, or preamble outside the JSON block.

{{
  "checkpoints": [
    {{"name": "ACCURATE_AND_GROUNDED", "result": "PASS", "reason": "One-sentence reason."}},
    {{"name": "BEGINNER_FRIENDLY_LANGUAGE", "result": "PASS", "reason": "One-sentence reason."}},
    {{"name": "TEACHES_BY_EXAMPLE", "result": "PASS", "reason": "One-sentence reason."}},
    {{"name": "NO_UNEXPLAINED_JARGON", "result": "PASS", "reason": "One-sentence reason."}},
    {{"name": "COVERS_KEY_POINTS", "result": "PASS", "reason": "One-sentence reason."}},
    {{"name": "COHERENT_TEACHING_FLOW", "result": "PASS", "reason": "One-sentence reason."}}
  ],
  "overall_result": "PASS",
  "failed_checkpoints_summary": "One paragraph combining all FAIL reasons, or empty string if overall_result is PASS."
}}

RULES FOR OUTPUT:
- result must be strictly "PASS" or "FAIL".
- overall_result is "PASS" ONLY if ALL 6 checkpoints are "PASS". If any single checkpoint is "FAIL", overall_result MUST be "FAIL".
"""