# PyProfiler — Python Code Complexity & Bottleneck Profiler

PyProfiler is an educational Python analysis toolkit that combines static abstract syntax tree (AST) inspection with runtime benchmarking. Inspect functions from a terminal or a local web dashboard to understand where code may become expensive.

## Features

- Function-level loop depth, recursion indicators, and estimated cyclomatic complexity.
- Heuristic Big-O estimates based on AST structure.
- Average execution time (milliseconds) for eligible zero-argument functions.
- Recommendations for common patterns such as nested work and expensive lookups.
- Optional AST tree visualization and an interactive FastAPI dashboard.

## Quick start

Run these commands from the repository root with Python 3.10+.

```bash
python -m venv .venv
```

Activate the virtual environment in Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```bash
source .venv/bin/activate
```

Install the pinned dependencies:

```bash
python -m pip install -r requirements.txt
```

### Terminal

```bash
python -m profiler.cli samples/slow_demo.py --tree
python -m profiler.cli samples/slow_demo.py --iterations 300
```

Replace the sample path with a trusted local Python file. The CLI prints a function table, timing results where available, and suggestions.

### Local dashboard

```bash
python -m uvicorn web.app:app --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000> in a browser and analyze the included sample or paste trusted Python code.

## Repository layout

| Path | Purpose |
| --- | --- |
| `profiler/ast_analyzer.py` | AST traversal and complexity estimates |
| `profiler/runtime_bench.py` | Runtime measurements |
| `profiler/advisor.py` | Pattern-based recommendations |
| `profiler/cli.py` | Rich terminal interface |
| `web/app.py` | FastAPI dashboard and analysis endpoint |
| `samples/slow_demo.py` | Example input for exploring results |
| `requirements.txt` | Python dependency versions |

## Hosted static walkthrough (Vercel)

The repository includes a self-contained interactive project walkthrough. The Vercel configuration serves only that static HTML page, which simulates analysis in the browser; it does not execute Python or measure real runtime. The actual CLI and FastAPI dashboard are for local, trusted-code use only.

Deploy using the repository root and the included `vercel.json`. It skips dependency installation and copies the walkthrough to `dist/index.html`.

## Limitations and safety

Big-O and cyclomatic complexity estimates are heuristic, not mathematical proofs; they may miss dependencies, input sizes, and indirect calls. Benchmarks vary depending on hardware and input. Functions requiring arguments are not benchmarked automatically.

**Trusted code only:** the benchmarker imports and executes supplied Python code in the local process. It is not sandboxed and may run top-level statements or functions with side effects. Do not analyze third-party or unknown code, do not expose the dashboard to untrusted users or the public internet, and do not paste sensitive data.

This is an educational analysis tool, not a production security scanner.
