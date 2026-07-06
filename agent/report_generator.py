import os
import json
from datetime import datetime


def generate_report(log_path: str = "reports/run_log.json", output_path: str = "reports/analysis_report.md"):
    with open(log_path, "r") as f:
        run_log = json.load(f)

    lines = []
    lines.append(f"# Data Analysis Report")
    lines.append(f"\n**Generated:** {run_log['timestamp']}")
    lines.append(f"**Dataset:** `{run_log['csv_path']}`")
    lines.append(f"**Question:** {run_log['question']}")
    lines.append(f"\n## Analysis Goal")
    lines.append(run_log["plan"]["goal"])

    lines.append(f"\n## Step-by-Step Results\n")

    total_steps = len(run_log["steps"])
    first_try_successes = 0
    total_attempts = 0

    for step_log in run_log["steps"]:
        step_num = step_log["step_number"]
        lines.append(f"### Step {step_num}: {step_log['description']}")

        attempts = step_log["attempts"]
        total_attempts += len(attempts)
        if len(attempts) == 1 and attempts[0]["success"]:
            first_try_successes += 1

        final_attempt = attempts[-1]
        status = "✅ Success" if step_log["final_success"] else "⚠️ Failed after max retries"
        lines.append(f"\n**Status:** {status} ({len(attempts)} attempt{'s' if len(attempts) > 1 else ''})")

        if step_log["final_success"] and final_attempt["stdout"].strip():
            lines.append(f"\n**Output:**\n```\n{final_attempt['stdout'].strip()}\n```")

        chart_path = f"step_{step_num}_chart.png"
        full_chart_path = os.path.join("reports", chart_path)
        if os.path.exists(full_chart_path):
            lines.append(f"\n![Step {step_num} chart]({chart_path})")

        if not step_log["final_success"]:
            lines.append(f"\n**Last error:**\n```\n{final_attempt['stderr'][-500:].strip()}\n```")

        lines.append("")

    lines.append("## Run Metrics\n")
    lines.append(f"- **Total steps:** {total_steps}")
    lines.append(f"- **Steps succeeded first try:** {first_try_successes}/{total_steps}")
    lines.append(f"- **Steps requiring self-correction:** {total_steps - first_try_successes}/{total_steps}")
    lines.append(f"- **Total code execution attempts:** {total_attempts}")
    lines.append(f"- **Average attempts per step:** {total_attempts / total_steps:.2f}")

    report_text = "\n".join(lines)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(report_text)

    print(f"Report saved to {output_path}")
    return report_text


if __name__ == "__main__":
    import sys
    log_path = sys.argv[1] if len(sys.argv) > 1 else "reports/run_log.json"
    generate_report(log_path)