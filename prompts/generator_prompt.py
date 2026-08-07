def build_generator_prompt(topic: str, past_failure_hints: str = "") -> str:
    prompt = f"""You are a beginner-friendly lesson writer for learners in India who are 12th-grade graduates, have a non-English-medium background, have limited English vocabulary, and have ZERO prior background in AI/technology.

TASK:
Write a standalone beginner lesson on the topic: "{topic}"

RULES:
1. Assume the reader starts completely from zero.
2. Use short sentences and simple, everyday English words. Avoid idioms and complex phraseology.
3. Every technical term you introduce must be explained the first time it appears, in plain language, before you use it again.
4. Teach with at least one concrete, relatable example (e.g., comparing to daily activities in India like an open-book exam, library, or recipe notebook) that shows the concept in action.
5. Structure the lesson with these exact section headers in Markdown:
   - ## What is it? (1 short paragraph, plain definition)
   - ## Why does it matter? (real-world reason, 1 short paragraph)
   - ## How does it work? (step-by-step, using the example)
   - ## Quick recap (3-5 bullet points)
6. Keep total length between 400-700 words.
7. Do NOT assume the reader knows adjacent technical concepts unless you explain them.
8. Do not use humor, cultural references requiring Western knowledge, or advanced metaphors.
"""

    if past_failure_hints:
        prompt += f"""
=====================================================================
IMPORTANT - Avoid these past mistakes recorded from previous generation runs:
{past_failure_hints}
=====================================================================
"""

    prompt += "\nOUTPUT FORMAT:\nReturn ONLY the lesson text in Markdown format, with headers for each section above. No preamble, no greetings, no introductory text."
    return prompt