# PyProfiler — Code Complexity & Bottleneck Profiler

Static Abstract Syntax Tree (AST) Big-O estimator and dynamic runtime benchmarker for Python.

## Setup
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Run CLI Mode
```bash
python -m profiler.cli samples/slow_demo.py --tree
```

## Run Web Dashboard Mode
```bash
uvicorn web.app:app --reload
```
Open `http://127.0.0.1:8000` in your browser.
