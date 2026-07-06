import json
import glob
import os


def aggregate_metrics(logs_dir: str = "reports", pattern: str = "run_log*.json"):
    log_files = glob.glob(os.path.join(logs_dir, pattern))
    if not log_files:
        print(f"No run logs found matching {pattern} in {logs_dir}")
        return

    total_steps = 0
    first_try_successes = 0
    self_corrected_successes = 0
    max_retry_failures = 0
    total_attempts = 0
    runs_summary = []

    for log_file in log_files:
        with open(log_file, "r") as f:
            run_log = json.load(f)

        run_steps = len(run_log["steps"])
        run_first_try = 0
        run_failures = 0

        for step in run_log["steps"]:
            attempts = step["attempts"]
            total_attempts += len(attempts)
            total_steps += 1

            if len(attempts) == 1 and attempts[0]["success"]:
                first_try_successes += 1
                run_first_try += 1
            elif step["final_success"]:
                self_corrected_successes += 1
            else:
                max_retry_failures += 1
                run_failures += 1

        runs_summary.append({
            "file": log_file,
            "question": run_log["question"],
            "steps": run_steps,
            "first_try": run_first_try,
            "failures": run_failures,
        })

    print("=" * 60)
    print("AGGREGATE METRICS ACROSS ALL RUNS")
    print("=" * 60)
    print(f"Total runs analyzed: {len(log_files)}")
    print(f"Total steps executed: {total_steps}")
    print(f"First-try success rate: {first_try_successes}/{total_steps} ({100*first_try_successes/total_steps:.1f}%)")
    print(f"Self-corrected success rate: {self_corrected_successes}/{total_steps} ({100*self_corrected_successes/total_steps:.1f}%)")
    print(f"Max-retry failure rate: {max_retry_failures}/{total_steps} ({100*max_retry_failures/total_steps:.1f}%)")
    print(f"Average attempts per step: {total_attempts/total_steps:.2f}")
    print("\nPer-run breakdown:")
    for run in runs_summary:
        print(f"  - {run['file']}: {run['first_try']}/{run['steps']} first-try, {run['failures']} unresolved - \"{run['question'][:50]}...\"")

    return {
        "total_runs": len(log_files),
        "total_steps": total_steps,
        "first_try_rate": first_try_successes / total_steps,
        "self_corrected_rate": self_corrected_successes / total_steps,
        "failure_rate": max_retry_failures / total_steps,
        "avg_attempts": total_attempts / total_steps,
    }


if __name__ == "__main__":
    aggregate_metrics()
