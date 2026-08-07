def build_regenerator_prompt(topic: str, previous_lesson: str, failure_summary: str) -> str:
    return f"""You previously wrote a beginner lesson on "{topic}" that FAILED quality review.
Fix it. Do not rewrite completely from scratch — revise the lesson to directly address every failure reason below while keeping what already worked well.

PREVIOUS LESSON DRAFT:
{previous_lesson}

FAILURE REASONS FROM EVALUATOR (You MUST fix every single one of these):
{failure_summary}

RULES & CONSTRAINTS:
1. Target reader: 12th-grade graduate from India, non-English-medium, limited vocabulary, zero background.
2. Short sentences, plain English, every technical term defined before/at first use.
3. Include at least one concrete relatable example.
4. Required Structure:
   - ## What is it?
   - ## Why does it matter?
   - ## How does it work?
   - ## Quick recap
5. Keep length between 400-700 words.

OUTPUT FORMAT:
Return ONLY the revised lesson text in Markdown format. No preamble, no explanation of what you changed."""