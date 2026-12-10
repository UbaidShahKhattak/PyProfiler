import argparse
import ast
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.tree import Tree

from profiler.advisor import generate_recommendations
from profiler.ast_analyzer import analyze_file
from profiler.runtime_bench import benchmark_module_from_path

console = Console()


def build_ast_tree(node: ast.AST, tree: Tree, depth: int = 0, max_depth: int = 4):
    if depth >= max_depth:
        return
    for child in ast.iter_child_nodes(node):
        label = f"[cyan]{type(child).__name__}[/]"
        if isinstance(child, ast.FunctionDef):
            label = f"[bold green]FunctionDef: {child.name}()[/]"
        elif isinstance(child, (ast.For, ast.While)):
            label = f"[bold yellow]{type(child).__name__} Loop (Line {child.lineno})[/]"
        branch = tree.add(label)
        build_ast_tree(child, branch, depth + 1, max_depth)


def run_cli():
    parser = argparse.ArgumentParser(description="Python Code Complexity & Bottleneck Profiler")
    parser.add_argument("filepath", nargs="?", default="samples/slow_demo.py", help="Path to target .py file")
    parser.add_argument("--tree", action="store_true", help="Display parsed AST structure")
    parser.add_argument("--iterations", type=int, default=300, help="Benchmark iterations for zero-arg functions")
    args = parser.parse_args()

    console.print(Panel(f"[bold cyan]Profiling File:[/] {args.filepath}", expand=False))

    reports = analyze_file(args.filepath)
    timings = benchmark_module_from_path(args.filepath, iterations=args.iterations)

    table = Table(title="Static Big-O & Dynamic Runtime Analysis", show_lines=True)
    table.add_column("Function", style="bold white")
    table.add_column("Lines", justify="center", style="dim")
    table.add_column("Loop Depth", justify="center")
    table.add_column("Cyclomatic", justify="center")
    table.add_column("Estimated Big-O", style="bold")
    table.add_column("Avg Runtime", justify="right")

    for r in reports:
        if "n^2" in r.estimated_big_o or "n^3" in r.estimated_big_o or "2^n" in r.estimated_big_o:
            big_o_styled = f"[bold red]{r.estimated_big_o}[/]"
        elif "O(n)" in r.estimated_big_o:
            big_o_styled = f"[yellow]{r.estimated_big_o}[/]"
        else:
            big_o_styled = f"[green]{r.estimated_big_o}[/]"

        runtime_str = f"{timings[r.name]:.4f} ms" if r.name in timings else "[dim]Requires args[/]"

        table.add_row(
            r.name,
            f"{r.lineno}-{r.end_lineno}",
            str(r.max_loop_depth),
            str(r.cyclomatic_complexity),
            big_o_styled,
            runtime_str,
        )

    console.print(table)

    tips = generate_recommendations(reports)
    if tips:
        formatted_tips = "\n".join(f"• {tip}" for tip in tips)
        console.print(Panel(formatted_tips, title="[bold yellow]Bottleneck Diagnostics & Fixes[/]", border_style="yellow"))
    else:
        console.print("[bold green]✓ Code looks clean — no major complexity bottlenecks detected.[/]")

    if args.tree:
        with open(args.filepath, "r", encoding="utf-8") as f:
            parsed = ast.parse(f.read(), filename=args.filepath)
        root_tree = Tree(f"[bold magenta]AST Root ({args.filepath})[/]")
        build_ast_tree(parsed, root_tree)
        console.print(root_tree)


if __name__ == "__main__":
    run_cli()
