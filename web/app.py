from dataclasses import asdict
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from profiler.advisor import generate_recommendations
from profiler.ast_analyzer import analyze_source
from profiler.runtime_bench import benchmark_source_code

app = FastAPI(title="PyProfiler Web Dashboard")


class CodePayload(BaseModel):
    code: str


@app.post("/api/analyze")
def analyze_endpoint(payload: CodePayload):
    try:
        reports = analyze_source(payload.code)
        timings = benchmark_source_code(payload.code, iterations=200)
        tips = generate_recommendations(reports)
        return {
            "status": "ok",
            "functions": [
                {**asdict(r), "runtime_ms": timings.get(r.name)}
                for r in reports
            ],
            "recommendations": tips,
        }
    except SyntaxError as e:
        return {"status": "error", "message": f"SyntaxError on line {e.lineno}: {e.msg}"}


@app.get("/", response_class=HTMLResponse)
def index():
    sample_path = Path("samples/slow_demo.py")
    default_code = sample_path.read_text(encoding="utf-8") if sample_path.exists() else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>PyProfiler — AST Complexity & Bottleneck Analyzer</title>
  <style>
    body {{ font-family: system-ui, sans-serif; background: #0f172a; color: #e2e8f0; margin: 0; padding: 2rem; }}
    .container {{ max-width: 1050px; margin: auto; }}
    h1 {{ color: #38bdf8; margin-bottom: 0.25rem; }}
    textarea {{ width: 100%; height: 240px; background: #1e293b; color: #f8fafc; border: 1px solid #334155;
                border-radius: 8px; padding: 1rem; font-family: monospace; font-size: 14px; box-sizing: border-box; }}
    button {{ background: #38bdf8; color: #0f172a; font-weight: 700; border: none; padding: 0.75rem 1.5rem;
              border-radius: 6px; cursor: pointer; margin-top: 0.75rem; font-size: 15px; }}
    button:hover {{ background: #7dd3fc; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 1.5rem; background: #1e293b; border-radius: 8px; overflow: hidden; }}
    th, td {{ padding: 0.75rem 1rem; text-align: left; border-bottom: 1px solid #334155; }}
    th {{ background: #020617; color: #94a3b8; }}
    .bad {{ color: #f87171; font-weight: bold; }}
    .warn {{ color: #facc15; font-weight: bold; }}
    .good {{ color: #4ade80; font-weight: bold; }}
    .tips {{ background: #1e293b; border-left: 4px solid #facc15; padding: 1rem; margin-top: 1.5rem; border-radius: 6px; }}
  </style>
</head>
<body>
  <div class="container">
    <h1>PyProfiler: AST Complexity & Bottleneck Analyzer</h1>
    <p>Paste any Python code below to inspect AST loop depth, Big-O estimates, and live runtime speed.</p>
    <textarea id="code">{default_code}</textarea>
    <button onclick="runAnalysis()">Analyze & Benchmark Code</button>
    <div id="output"></div>
  </div>
  <script>
    async function runAnalysis() {{
      const code = document.getElementById('code').value;
      const res = await fetch('/api/analyze', {{
        method: 'POST',
        headers: {{ 'Content-Type': 'application/json' }},
        body: JSON.stringify({{ code }})
      }});
      const data = await res.json();
      const out = document.getElementById('output');
      if (data.status === 'error') {{
        out.innerHTML = `<p class="bad">${{data.message}}</p>`;
        return;
      }}
      let rows = data.functions.map(fn => {{
        let cls = fn.estimated_big_o.includes('n^2') || fn.estimated_big_o.includes('2^n') ? 'bad'
                : fn.estimated_big_o.includes('O(n)') ? 'warn' : 'good';
        let rt = fn.runtime_ms !== null ? fn.runtime_ms + ' ms' : 'Requires args';
        return `<tr>
          <td><strong>${{fn.name}}()</strong></td>
          <td>${{fn.lineno}}-${{fn.end_lineno}}</td>
          <td>${{fn.max_loop_depth}}</td>
          <td>${{fn.cyclomatic_complexity}}</td>
          <td class="${{cls}}">${{fn.estimated_big_o}}</td>
          <td>${{rt}}</td>
        </tr>`;
      }}).join('');
      let tipsHtml = data.recommendations.length
        ? `<div class="tips"><strong>Bottleneck Diagnostics:</strong><ul>` +
          data.recommendations.map(t => `<li>${{t}}</li>`).join('') + `</ul></div>`
        : `<div class="tips" style="border-color:#4ade80">No major complexity bottlenecks detected.</div>`;
      out.innerHTML = `<table>
        <thead><tr><th>Function</th><th>Lines</th><th>Loop Depth</th><th>Cyclomatic</th><th>Estimated Big-O</th><th>Avg Time</th></tr></thead>
        <tbody>${{rows}}</tbody>
      </table>${{tipsHtml}}`;
    }}
    runAnalysis();
  </script>
</body>
</html>"""
