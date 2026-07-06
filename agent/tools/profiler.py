import pandas as pd
import json


def profile_csv(filepath: str, sample_rows: int = 5) -> dict:
    """
    Generates a structured profile of a CSV file for LLM grounding.
    Returns a dict with shape, dtypes, nulls, sample data, and basic stats.
    """
    df = pd.read_csv(filepath)

    profile = {
        "filepath": filepath,
        "shape": {"rows": df.shape[0], "columns": df.shape[1]},
        "columns": list(df.columns),
        "dtypes": {col: str(dtype) for col, dtype in df.dtypes.items()},
        "null_counts": df.isnull().sum().to_dict(),
        "null_percentages": (df.isnull().mean() * 100).round(2).to_dict(),
        "sample_rows": df.head(sample_rows).to_dict(orient="records"),
        "numeric_summary": {},
        "categorical_summary": {},
    }

    numeric_cols = df.select_dtypes(include="number").columns
    if len(numeric_cols) > 0:
        profile["numeric_summary"] = df[numeric_cols].describe().round(2).to_dict()

    categorical_cols = df.select_dtypes(include="object").columns
    for col in categorical_cols:
        unique_vals = df[col].nunique()
        profile["categorical_summary"][col] = {
            "unique_values": int(unique_vals),
            "top_values": df[col].value_counts().head(5).to_dict(),
        }

    return profile


def profile_to_prompt_string(profile: dict) -> str:
    """
    Converts the profile dict into a readable string block for LLM context.
    """
    lines = []
    lines.append(f"Dataset: {profile['filepath']}")
    lines.append(f"Shape: {profile['shape']['rows']} rows x {profile['shape']['columns']} columns")
    lines.append(f"Columns: {', '.join(profile['columns'])}")
    lines.append("\nColumn types:")
    for col, dtype in profile["dtypes"].items():
        null_pct = profile["null_percentages"].get(col, 0)
        lines.append(f"  - {col}: {dtype} ({null_pct}% null)")

    if profile["numeric_summary"]:
        lines.append("\nNumeric column stats:")
        for col, stats in profile["numeric_summary"].items():
            lines.append(f"  - {col}: mean={stats.get('mean')}, min={stats.get('min')}, max={stats.get('max')}")

    if profile["categorical_summary"]:
        lines.append("\nCategorical column summaries:")
        for col, summary in profile["categorical_summary"].items():
            lines.append(f"  - {col}: {summary['unique_values']} unique values, top: {list(summary['top_values'].keys())[:3]}")

    lines.append(f"\nSample rows (first {len(profile['sample_rows'])}):")
    lines.append(json.dumps(profile["sample_rows"], indent=2, default=str))

    return "\n".join(lines)


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python profiler.py <path_to_csv>")
        sys.exit(1)

    result = profile_csv(sys.argv[1])
    print(profile_to_prompt_string(result))