import ast
from dataclasses import dataclass, field


@dataclass
class FunctionReport:
    name: str
    lineno: int
    end_lineno: int
    max_loop_depth: int = 0
    is_recursive: bool = False
    recursive_calls: int = 0
    cyclomatic_complexity: int = 1
    estimated_big_o: str = "O(1)"
    warnings: list[str] = field(default_factory=list)


class FunctionBodyInspector(ast.NodeVisitor):
    """Traverses a function AST to measure loop nesting, recursion, and anti-patterns."""

    def __init__(self, func_name: str):
        self.func_name = func_name
        self.current_loop_depth = 0
        self.max_loop_depth = 0
        self.recursive_calls = 0
        self.complexity = 1
        self.warnings: list[str] = []

    def visit_For(self, node: ast.For):
        self.complexity += 1
        self.current_loop_depth += 1
        self.max_loop_depth = max(self.max_loop_depth, self.current_loop_depth)
        self.generic_visit(node)
        self.current_loop_depth -= 1

    def visit_AsyncFor(self, node: ast.AsyncFor):
        self.complexity += 1
        self.current_loop_depth += 1
        self.max_loop_depth = max(self.max_loop_depth, self.current_loop_depth)
        self.generic_visit(node)
        self.current_loop_depth -= 1

    def visit_While(self, node: ast.While):
        self.complexity += 1
        self.current_loop_depth += 1
        self.max_loop_depth = max(self.max_loop_depth, self.current_loop_depth)
        self.generic_visit(node)
        self.current_loop_depth -= 1

    def visit_ListComp(self, node: ast.ListComp):
        depth_added = len(node.generators)
        self.complexity += depth_added
        self.max_loop_depth = max(self.max_loop_depth, self.current_loop_depth + depth_added)
        self.generic_visit(node)

    def visit_If(self, node: ast.If):
        self.complexity += 1
        self.generic_visit(node)

    def visit_ExceptHandler(self, node: ast.ExceptHandler):
        self.complexity += 1
        self.generic_visit(node)

    def visit_BoolOp(self, node: ast.BoolOp):
        self.complexity += len(node.values) - 1
        self.generic_visit(node)

    def visit_Compare(self, node: ast.Compare):
        if self.current_loop_depth > 0:
            for op in node.ops:
                if isinstance(op, (ast.In, ast.NotIn)):
                    self.warnings.append(
                        f"Line {node.lineno}: Membership lookup ('in') inside loop — "
                        "convert list targets to a set/dict for O(1) lookups."
                    )
        self.generic_visit(node)

    def visit_AugAssign(self, node: ast.AugAssign):
        if self.current_loop_depth > 0 and isinstance(node.op, ast.Add):
            self.warnings.append(
                f"Line {node.lineno}: Augmented '+=' inside loop — "
                "if concatenating strings, append to a list and use ''.join()."
            )
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call):
        if isinstance(node.func, ast.Name) and node.func.id == self.func_name:
            self.recursive_calls += 1
        elif isinstance(node.func, ast.Attribute) and node.func.attr == "insert" and self.current_loop_depth > 0:
            if node.args and isinstance(node.args[0], ast.Constant) and node.args[0].value == 0:
                self.warnings.append(
                    f"Line {node.lineno}: list.insert(0, ...) inside loop is O(n) per shift — "
                    "use collections.deque.appendleft() instead."
                )
        self.generic_visit(node)


def estimate_big_o(depth: int, recursive_calls: int) -> str:
    if recursive_calls >= 2:
        return "O(2^n) [Exponential Recursion]"
    if recursive_calls == 1 and depth == 0:
        return "O(n) / O(log n) [Linear Recursion]"
    if recursive_calls == 1 and depth >= 1:
        return f"O(n^{depth + 1}) [Loop + Recursion]"
    if depth == 0:
        return "O(1)"
    if depth == 1:
        return "O(n)"
    return f"O(n^{depth})"


def analyze_source(source: str, filename: str = "<string>") -> list[FunctionReport]:
    tree = ast.parse(source, filename=filename)
    reports: list[FunctionReport] = []

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            inspector = FunctionBodyInspector(node.name)
            for stmt in node.body:
                inspector.visit(stmt)

            big_o = estimate_big_o(inspector.max_loop_depth, inspector.recursive_calls)
            reports.append(
                FunctionReport(
                    name=node.name,
                    lineno=node.lineno,
                    end_lineno=getattr(node, "end_lineno", node.lineno),
                    max_loop_depth=inspector.max_loop_depth,
                    is_recursive=inspector.recursive_calls > 0,
                    recursive_calls=inspector.recursive_calls,
                    cyclomatic_complexity=inspector.complexity,
                    estimated_big_o=big_o,
                    warnings=inspector.warnings,
                )
            )

    return reports


def analyze_file(filepath: str) -> list[FunctionReport]:
    with open(filepath, "r", encoding="utf-8") as f:
        source = f.read()
    return analyze_source(source, filename=filepath)
