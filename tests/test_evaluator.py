import os
import sys
import json
from langchain_openai import AzureChatOpenAI

# Add root folder to python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from config.settings import (
    AZURE_OPENAI_API_KEY,
    AZURE_OPENAI_ENDPOINT,
    AZURE_OPENAI_DEPLOYMENT_NAME,
    AZURE_OPENAI_API_VERSION,
    TEMPERATURE_EVALUATION
)
from prompts.evaluator_prompt import build_evaluator_prompt
from graph.nodes import _clean_json_string

BAD_LESSON = """
## What is it?
RAG utilizes dense vector space embeddings and high-dimensional similarity metrics to retrieve context from a vector database to perform generative inference.

## Why does it matter?
It mitigates hallucination and improves context window relevance through parametric and non-parametric memory access.

## How does it work?
1. Query gets embedded.
2. Cosine similarity matching against index.
3. Augment prompt and generate output via LLM.

## Quick recap
- Embeddings are computed.
- Context is retrieved.
- LLM outputs text.
"""

def test_deliberate_bad_lesson():
    print("\n=== Testing Evaluator with Deliberately Bad Lesson ===")
    
    llm = AzureChatOpenAI(
        azure_endpoint=AZURE_OPENAI_ENDPOINT,
        azure_deployment=AZURE_OPENAI_DEPLOYMENT_NAME,
        openai_api_version=AZURE_OPENAI_API_VERSION,
        api_key=AZURE_OPENAI_API_KEY,
        temperature=TEMPERATURE_EVALUATION
    )
    
    prompt = build_evaluator_prompt(BAD_LESSON)
    response = llm.invoke(prompt)
    cleaned_json = _clean_json_string(response.content)
    eval_dict = json.loads(cleaned_json)
    
    print("\nEvaluator Output JSON:")
    print(json.dumps(eval_dict, indent=2))
    
    # Assertions
    assert eval_dict["overall_result"] == "FAIL", "Bad lesson should have FAILED!"
    
    checkpoints = {cp["name"]: cp["result"] for cp in eval_dict["checkpoints"]}
    assert checkpoints.get("NO_UNEXPLAINED_JARGON") == "FAIL", "NO_UNEXPLAINED_JARGON must fail!"
    assert checkpoints.get("TEACHES_BY_EXAMPLE") == "FAIL", "TEACHES_BY_EXAMPLE must fail!"
    
    print("\n[SUCCESS] Evaluator accurately caught all deliberate errors!")

if __name__ == "__main__":
    test_deliberate_bad_lesson()