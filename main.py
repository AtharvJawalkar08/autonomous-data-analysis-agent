import sys
import os
from agent.orchestrator import run_full_analysis
from agent.report_generator import generate_report
from agent.tools.health_check import check_ollama_running


def run_pipeline(csv_path: str, question: str):
    print(f"\n{'#'*70}")
    print(f"# AUTONOMOUS DATA ANALYSIS AGENT")
    print(f"# Dataset: {csv_path}")
    print(f"# Question: {question}")
    print(f"{'#'*70}\n")

    if not os.path.exists(csv_path):
        print(f"ERROR: File not found: {csv_path}")
        sys.exit(1)

    if not check_ollama_running():
        print("ERROR: Ollama is not running. Start it with: ollama serve")
        sys.exit(1)

    log_path = run_full_analysis(csv_path, question)

    print(f"\n{'#'*70}")
    print("# Generating final report...")
    print(f"{'#'*70}\n")

    generate_report(log_path=log_path)

    print(f"\n{'#'*70}")
    print("# PIPELINE COMPLETE")
    print(f"# Report: reports/analysis_report.md")
    print(f"{'#'*70}\n")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python main.py <csv_path> <question>")
        print('Example: python main.py data/sample_csvs/telco_churn_clean.csv "What drives customer churn?"')
        sys.exit(1)

    csv_path = sys.argv[1]
    question = " ".join(sys.argv[2:])
    run_pipeline(csv_path, question)
