import os
import sys
import json
from datetime import datetime
from agent.tools.profiler import profile_csv, profile_to_prompt_string
from agent.tools.executor import execute_code
from agent.coder import generate_code, fix_code
from agent.planner import generate_plan

MAX_RETRIES = int(os.getenv("MAX_SELF_CORRECTION_RETRIES", 3))


def run_full_analysis(csv_path: str, question: str, log_path: str = None):
    if log_path is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_path = f"reports/run_log_{timestamp}.json"

    profile = profile_csv(csv_path)
    profile_text = profile_to_prompt_string(profile)

    plan = generate_plan(csv_path, question)
    print("=== PLAN ===")
    print(json.dumps(plan, indent=2))

    run_log = {
        "timestamp": datetime.now().isoformat(),
        "csv_path": csv_path,
        "question": question,
        "plan": plan,
        "steps": [],
    }

    accumulated_output = ""

    for step in plan["steps"]:
        step_number = step["step_number"]
        print(f"\n{'='*60}")
        print(f"STEP {step_number}: {step['description']}")
        print(f"{'='*60}")

        step_log = {
            "step_number": step_number,
            "description": step["description"],
            "attempts": [],
            "final_success": False,
        }

        code = generate_code(step, profile_text, accumulated_output)
        attempt = 0

        while attempt <= MAX_RETRIES:
            attempt += 1
            print(f"\n--- Attempt {attempt} ---")
            print(code)

            result = execute_code(code, csv_path)

            step_log["attempts"].append({
                "attempt_number": attempt,
                "code": code,
                "success": result["success"],
                "stdout": result["stdout"],
                "stderr": result["stderr"],
            })

            if result["success"]:
                print(f"Success on attempt {attempt}")
                print("Output:", result["stdout"])
                accumulated_output += f"\nStep {step_number} output:\n{result['stdout']}\n"
                step_log["final_success"] = True
                break
            else:
                print(f"Failed on attempt {attempt}")
                print("Error:", result["stderr"][-500:])

                if attempt <= MAX_RETRIES:
                    print("Attempting self-correction...")
                    code = fix_code(code, result["stderr"], profile_text)
                else:
                    print(f"Max retries ({MAX_RETRIES}) reached. Moving to next step.")

        run_log["steps"].append(step_log)

    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    with open(log_path, "w") as f:
        json.dump(run_log, f, indent=2)

    print(f"\n\nFull run log saved to {log_path}")
    return log_path


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python -m agent.orchestrator <csv_path> <question>")
        sys.exit(1)

    csv_path = sys.argv[1]
    question = " ".join(sys.argv[2:])
    run_full_analysis(csv_path, question)
