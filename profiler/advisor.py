from profiler.ast_analyzer import FunctionReport


def generate_recommendations(reports: list[FunctionReport]) -> list[str]:
    """Generates human-readable refactoring tips from static AST metrics."""
    tips: list[str] = []

    for r in reports:
        if r.max_loop_depth >= 2:
            tips.append(
                f"{r.name}() [Line {r.lineno}]: Detected {r.max_loop_depth} nested loops ({r.estimated_big_o}). "
                "Consider indexing inner collections with a dict/set to flatten to O(n)."
            )
        if r.recursive_calls >= 2:
            tips.append(
                f"{r.name}() [Line {r.lineno}]: Branching recursion ({r.estimated_big_o}). "
                "Add @functools.lru_cache or convert to dynamic programming."
            )
        if r.cyclomatic_complexity >= 8:
            tips.append(
                f"{r.name}() [Line {r.lineno}]: High cyclomatic complexity ({r.cyclomatic_complexity}). "
                "Split conditional branches into smaller helper functions."
            )
        for warning in r.warnings:
            tips.append(f"{r.name}(): {warning}")

    return tips
