import os
import json
import ollama
from dotenv import load_dotenv
from agent.tools.profiler import profile_csv, profile_to_prompt_string

load_dotenv()

MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")

PLANNING_SYSTEM_PROMPT = """You are a data analysis planning agent. Given a dataset profile and a user question, produce a step-by-step analysis plan.

Return ONLY valid JSON in this exact structure, no other text:
{
  "goal": "<restate the user's question in one sentence>",
  "steps": [
    {
      "step_number": 1,
      "description": "<what this step does>",
      "type": "<one of: filter, aggregate, transform, visualize, statistical_test>",
      "expected_output": "<what this step should produce>"
    }
  ]
}

Rules:
- Keep plans to 3-6 steps.
- Each step should be small enough to implement in a single pandas code block.
- The last step should always produce a final answer or visualization relevant to the goal.
- Do not write code. Only plan.
"""


def generate_plan(csv_path: str, user_question: str) -> dict:
    profile = profile_csv(csv_path)
    profile_text = profile_to_prompt_string(profile)

    user_prompt = f"""Dataset profile:
{profile_text}

User question: {user_question}

Produce the analysis plan as JSON."""

    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": PLANNING_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    )

    raw_content = response["message"]["content"].strip()

    # Strip markdown code fences if the model adds them
    if raw_content.startswith("```"):
        raw_content = raw_content.split("```")[1]
        if raw_content.startswith("json"):
            raw_content = raw_content[4:]
    raw_content = raw_content.strip()

    try:
        plan = json.loads(raw_content)
    except json.JSONDecodeError as e:
        raise ValueError(f"Failed to parse plan JSON. Raw output:\n{raw_content}") from e

    return plan


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 3:
        print("Usage: python planner.py <csv_path> <question>")
        sys.exit(1)

    csv_path = sys.argv[1]
    question = " ".join(sys.argv[2:])

    plan = generate_plan(csv_path, question)
    print(json.dumps(plan, indent=2))