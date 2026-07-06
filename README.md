# Autonomous Data Analysis Agent

An agentic AI system that takes a raw CSV and a natural-language question, then autonomously plans a multi-step analysis, writes and executes its own pandas code, self-corrects on errors, and produces a polished written report — with no human intervention beyond the initial question.

This is the 6th project in my data science portfolio, following Resume Screener, Smart Retail Restocking Dashboard, Churn Predictor, Data Analyst Job Market Analyzer, and RAG Career Advisor. It marks a deliberate step up from retrieval-based Q&A (RAG Advisor) to genuine agentic behavior: planning, tool use, execution, and self-correction.

## Why This Project

Most "AI data analyst" demos are a single LLM call wrapped in a chat UI — ask a question, get an answer, no verification that the answer is even correct. This project instead builds a real agent loop: the system plans its approach before writing code, executes that code in a sandboxed environment, reads its own errors when things break, and retries with revised code — the same debugging loop a human analyst would run, done autonomously.

## How It Works

1. **Profile** — the agent reads the CSV and builds a structured profile (schema, dtypes, null %, sample rows, summary stats) to ground the LLM in the actual data before it reasons about it.
2. **Plan** — given the profile and the user's question, the LLM produces a structured, multi-step JSON analysis plan (filter, transform, test, visualize).
3. **Generate & Execute** — for each step, the LLM writes pandas code, which runs in an isolated subprocess sandbox with a timeout.
4. **Self-Correct** — if execution fails, the traceback is fed back to the LLM, which revises the code and retries, up to a capped number of attempts.
5. **Report** — once all steps complete (successfully or exhausted), the agent assembles a Markdown report with each step's output, embedded charts, and aggregate run metrics.

```mermaid
flowchart TD
    A[Raw CSV + Question] --> B[Profiler: schema, dtypes, nulls, stats]
    B --> C[Planner LLM: generates multi-step JSON plan]
    C --> D[Coder LLM: writes pandas code for step]
    D --> E[Sandboxed Executor: runs code]
    E -->|Success| F[Record output, move to next step]
    E -->|Failure| G[Fixer LLM: reads traceback, revises code]
    G --> H{Retries left?}
    H -->|Yes| E
    H -->|No| I[Log failure, move to next step]
    F --> J{More steps?}
    I --> J
    J -->|Yes| D
    J -->|No| K[Report Generator: Markdown plus charts plus metrics]
```

## Tech Stack

- **Orchestration:** Custom Python agent loop (plan, generate, execute, self-correct)
- **LLM:** Ollama (llama3.1:8b) as primary, consistent with my RAG Career Advisor stack, with an Anthropic API fallback path available
- **Execution sandbox:** Restricted Python subprocess with timeout, isolated from the main process
- **Data:** pandas, numpy, statsmodels, scikit-learn
- **Visualization:** matplotlib, seaborn
- **Environment:** Python venv, VS Code, Windows/PowerShell

## Results — Real Metrics

Across 4 runs (2 datasets, 3 distinct analytical questions), 18 total agent steps were executed:

| Metric | Value |
|---|---|
| First-try success rate | 7/18 (38.9%) |
| Self-corrected success rate | 7/18 (38.9%) |
| Combined success rate | 14/18 (77.8%) |
| Max-retry failure rate (needs human review) | 4/18 (22.2%) |
| Average attempts per step | 2.22 |
| Max retries allowed per step | 3 |

Roughly 4 in 5 steps produced working, correct code without any human intervention, either immediately or after the agent debugged its own mistake.

## Reflection: What Self-Correction Can and Cannot Do

**Where it works well:** The most common failure mode by far was a missing import (e.g. `NameError: name 'sns' is not defined`). The LLM would write seaborn/matplotlib code but forget the import line. This class of error was almost always fixed within a single retry, since it is a small, unambiguous, mechanical fix.

**Where it makes partial progress but does not converge:** In a step asking for an ANOVA-style statistical test, the agent cycled through three genuinely different bugs across its retry budget: a `patsy` formula evaluation error, then a `melt()` column mismatch introduced by its own fix, then a `ValueError` about the regression target having multiple columns. Each fix was a reasonable response to the immediately preceding error, but the agent never had enough retries to reach fully correct code. This shows self-correction as an imperfect, incremental search process rather than a guaranteed convergence.

**Where it is structurally blind:** Missing Python packages (`ModuleNotFoundError` for statsmodels, later scikit-learn) could not be fixed by the retry loop at all. The agent kept trying different import syntaxes across every attempt, never recognizing that the real problem was outside its control. Self-correction can fix logic and syntax, but it has no mechanism to install a missing dependency. A natural extension would be a pre-flight check that detects `ModuleNotFoundError` specifically and attempts a `pip install` before burning a retry attempt on it.

**A subtler failure mode:** In one case, a fix introduced a `NameError` on a variable (`output`) that never existed in the actual code. The model appeared to reference a variable name from an earlier, unrelated part of its own reasoning rather than grounding its fix in the actual traceback and available scope. This illustrates a local 8B model's occasional context-tracking weakness compared to what a larger API-based model might do more reliably.

## Known Limitations

- Ollama must be running before the pipeline starts (`ollama serve`, or confirm the background service is active). The agent includes a pre-flight health check that fails fast with a clear message rather than a raw connection error.
- Self-correction is dependency-blind, as described above.
- Retry cap is fixed at 3. Some genuinely fixable bugs (like the multi-step ANOVA case) may need more attempts than the cap allows; this is a tunable tradeoff between cost/time and success rate.
- Local 8B model reasoning is not always self-consistent. Occasional hallucinated variable names or logically redundant plan steps were observed. An API-based model would likely reduce this, at the cost of local-only operation.

## Project Structure

```
autonomous-data-analysis-agent/
├── agent/
│   ├── planner.py
│   ├── coder.py
│   ├── orchestrator.py
│   ├── report_generator.py
│   ├── metrics.py
│   └── tools/
│       ├── profiler.py
│       ├── executor.py
│       └── health_check.py
├── data/sample_csvs/
├── reports/
├── main.py
└── requirements.txt
```

## Sample Output

Below are two real charts generated during actual test runs, illustrating the agent's core behavior — including its ability to recover from its own mistakes.

### First-Try Success

![Step 1 Chart](reports/step_1_chart.png)

This chart was generated correctly on the first attempt, with no errors or retries needed.

### Self-Corrected Success

![Step 2 Chart](reports/step_2_chart.png)

This chart required one retry to produce. The agent's initial code attempt failed, and the self-correction loop diagnosed the error, regenerated the code, and successfully produced this chart on the second attempt — demonstrating the agent's core self-correction capability in action, not just in theory.

## Usage

```powershell
ollama serve
python main.py data/sample_csvs/telco_churn_clean.csv "What factors are most associated with customer churn?"
```

Output: a full `reports/analysis_report.md` with step-by-step results, embedded charts, and run metrics, generated entirely autonomously from a single command.
