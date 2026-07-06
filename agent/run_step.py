import sys
import json
from agent.tools.profiler import profile_csv, profile_to_prompt_string
from agent.tools.executor import execute_code
from agent.coder import generate_code
from agent.planner import generate_plan


def run_single_step_demo(csv_path: str, question: str):
    plan = generate_plan(csv_path, question)
    profile = profile_csv(csv_path)
    profile_text = profile_to_prompt_string(profile)

    print("=== PLAN ===")
    print(json.dumps(plan, indent=2))

    first_step = plan["steps"][0]
    print(f"\n=== EXECUTING STEP 1: {first_step['description']} ===")

    code = generate_code(first_step, profile_text)
    print("\n--- Generated code ---")
    print(code)

    result = execute_code(code, csv_path)
    print("\n--- Execution result ---")
    print("Success:", result["success"])
    print("STDOUT:", result["stdout"])
    if not result["success"]:
        print("STDERR:", result["stderr"])


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python -m agent.run_step <csv_path> <question>")
        sys.exit(1)

    csv_path = sys.argv[1]
    question = " ".join(sys.argv[2:])
    run_single_step_demo(csv_path, question)