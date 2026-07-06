import subprocess
import sys
import tempfile
import os


def execute_code(code: str, csv_path: str, timeout: int = 15) -> dict:
    """
    Executes a block of pandas code in a restricted subprocess.
    The code has access to a pre-loaded DataFrame `df` and can print results.
    Returns dict with success flag, stdout, stderr, and the code that was run.
    """
    wrapper = f"""
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

df = pd.read_csv(r"{csv_path}")

{code}
"""

    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False, encoding="utf-8") as f:
        f.write(wrapper)
        temp_path = f.name

    try:
        result = subprocess.run(
            [sys.executable, temp_path],
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        success = result.returncode == 0
        return {
            "success": success,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "code": code,
        }
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "stdout": "",
            "stderr": f"Execution timed out after {timeout} seconds.",
            "code": code,
        }
    finally:
        os.unlink(temp_path)


if __name__ == "__main__":
    test_code = """
print(df.shape)
print(df['Churn'].value_counts())
"""
    result = execute_code(test_code, "data/sample_csvs/telco_churn_clean.csv")
    print("SUCCESS:", result["success"])
    print("STDOUT:\n", result["stdout"])
    print("STDERR:\n", result["stderr"])