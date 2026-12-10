import importlib.util
import tempfile
import timeit
from pathlib import Path


def benchmark_module_from_path(filepath: str, iterations: int = 300) -> dict[str, float]:
    """Safely imports zero-argument functions and measures average execution time in milliseconds."""
    path = Path(filepath).resolve()
    spec = importlib.util.spec_from_file_location("target_profile_module", path)
    if not spec or not spec.loader:
        return {}

    module = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(module)
    except Exception:
        return {}

    timings_ms: dict[str, float] = {}
    for attr_name in dir(module):
        if attr_name.startswith("_"):
            continue
        obj = getattr(module, attr_name)
        if callable(obj) and getattr(obj, "__module__", "") == "target_profile_module":
            code_obj = getattr(obj, "__code__", None)
            if code_obj and code_obj.co_argcount == 0:
                try:
                    elapsed_sec = timeit.timeit(obj, number=iterations)
                    timings_ms[attr_name] = round((elapsed_sec / iterations) * 1000, 4)
                except Exception:
                    continue

    return timings_ms


def benchmark_source_code(source: str, iterations: int = 300) -> dict[str, float]:
    """Writes raw code string to a temp file and benchmarks zero-argument functions."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", encoding="utf-8", delete=True) as tmp:
        tmp.write(source)
        tmp.flush()
        return benchmark_module_from_path(tmp.name, iterations=iterations)
