import os
import ollama
from dotenv import load_dotenv

load_dotenv()

MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")

CODER_SYSTEM_PROMPT = """You are a Python data analysis code generator. Given a dataset profile, an analysis plan step, and results from previous steps, write pandas code to accomplish this ONE step.

Rules:
- Assume a DataFrame `df` is already loaded — do NOT reload the CSV.
- Only use pandas, numpy, matplotlib.pyplot (as plt), and seaborn (as sns) if needed.
- If the step produces a visualization, save it with plt.savefig('{chart_path}') instead of plt.show().
- Print any numeric/text results so they appear in stdout.
- Return ONLY the Python code. No explanations, no markdown fences, no comments about what you're doing.
"""


def generate_code(step: dict, profile_text: str, previous_outputs: str = "") -> str:
    chart_path = f"reports/step_{step['step_number']}_chart.png"

    user_prompt = f"""Dataset profile:
{profile_text}

Previous step outputs so far:
{previous_outputs if previous_outputs else "(none yet)"}

Current step to implement:
Step {step['step_number']}: {step['description']}
Type: {step['type']}
Expected output: {step['expected_output']}

Write the pandas code for this step only."""

    system_prompt = CODER_SYSTEM_PROMPT.format(chart_path=chart_path)

    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )

    code = response["message"]["content"].strip()

    if code.startswith("```"):
        code = code.split("```")[1]
        if code.startswith("python"):
            code = code[6:]
        code = code.strip()
        if code.endswith("```"):
            code = code[:-3].strip()

    return code
FIXER_SYSTEM_PROMPT = """You are a Python debugging assistant. You are given a pandas code block that failed, along with the error traceback. Fix the code so it runs successfully.

Rules:
- Assume a DataFrame `df` is already loaded — do NOT reload the CSV.
- If the code saves a chart, keep using the same file path already present in the code — do not change it.
- Return ONLY the corrected Python code. No explanations, no markdown fences.
- Keep the same intent as the original code, just fix the bug.
"""


def fix_code(broken_code: str, error_message: str, profile_text: str) -> str:
    user_prompt = f"""Dataset profile:
{profile_text}

This code failed:
{broken_code}

Error traceback:
{error_message}

Fix the code."""

    response = ollama.chat(
        model=MODEL,
        messages=[
            {"role": "system", "content": FIXER_SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    )

    code = response["message"]["content"].strip()

    if code.startswith("```"):
        code = code.split("```")[1]
        if code.startswith("python"):
            code = code[6:]
        code = code.strip()
        if code.endswith("```"):
            code = code[:-3].strip()

    return code