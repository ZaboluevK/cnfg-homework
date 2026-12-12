"""Check repository formatting rules from the homework assignment."""

import ast
from pathlib import Path
import re
import subprocess
import sys

import pycodestyle
from radon.complexity import cc_visit


project_root = Path(__file__).resolve().parents[1]
limits = {"file": 1000, "line": 80, "function": 40,
          "arguments": 7, "complexity": 10}
snake_case = re.compile(r"[a-z_][a-z0-9_]*\Z")
class_case = re.compile(r"[A-Z][a-zA-Z0-9]*\Z")


def identifier(node):
    """Return a declared identifier and the appropriate naming pattern."""
    if isinstance(node, ast.ClassDef):
        return node.name, class_case
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return node.name, snake_case
    if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
        return node.id, snake_case
    if isinstance(node, ast.arg):
        return node.arg, snake_case
    if isinstance(node, ast.alias) and node.asname:
        return node.asname, snake_case
    if isinstance(node, ast.ExceptHandler) and node.name:
        return node.name, snake_case
    return None, snake_case


def function_issues(node):
    """Check function size and all categories of parameters."""
    errors = []
    if node.end_lineno - node.lineno + 1 > limits["function"]:
        errors.append("function exceeds 40 lines")
    args = node.args
    count = len(args.posonlyargs) + len(args.args) + len(args.kwonlyargs)
    count += int(args.vararg is not None) + int(args.kwarg is not None)
    if count > limits["arguments"]:
        errors.append("function has more than 7 parameters")
    return errors


def comparison_issues(node):
    """Find direct numeric literals in comparisons."""
    if not isinstance(node, ast.Compare):
        return []
    errors = []
    for value in [node.left, *node.comparators]:
        if isinstance(value, ast.UnaryOp):
            value = value.operand
        if isinstance(value, ast.Constant):
            if type(value.value) in (int, float, complex):
                errors.append("numeric literal in comparison")
    return errors


def node_issues(node):
    """Check names, docstrings, function limits and numeric comparisons."""
    errors = []
    name, pattern = identifier(node)
    if name and not pattern.fullmatch(name):
        errors.append(f"invalid identifier: {name}")
    definitions = (ast.Module, ast.ClassDef, ast.FunctionDef,
                   ast.AsyncFunctionDef)
    if isinstance(node, definitions) and not ast.get_docstring(node):
        errors.append("missing docstring")
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        errors.extend(function_issues(node))
    errors.extend(comparison_issues(node))
    return errors


def source_issues(source, label):
    """Check Python syntax-tree rules and cyclomatic complexity."""
    errors = []
    tree = ast.parse(source, filename=label)
    for node in ast.walk(tree):
        for message in node_issues(node):
            line = getattr(node, "lineno", 1)
            errors.append(f"{label}:{line}: {message}")
    for block in cc_visit(source):
        if block.complexity > limits["complexity"]:
            errors.append(f"{label}:{block.lineno}: complexity exceeds 10")
    return errors


def python_files():
    """Find project Python files without traversing the virtual environment."""
    return sorted(path for folder in ("src", "tests", "tools")
                  for path in (project_root / folder).rglob("*.py"))


def git_output(*arguments):
    """Read repository metadata without changing user Git configuration."""
    command = ["git", "-c", f"safe.directory={project_root.as_posix()}",
               "-C", str(project_root), *arguments]
    return subprocess.check_output(command, encoding="utf-8")


def repository_issues():
    """Check required layout, tracked artifacts and scoped commit messages."""
    errors = []
    required = ("README.md", ".gitignore", "src", "tests", "run.bat")
    for name in required:
        if not (project_root / name).exists():
            errors.append(f"missing required path: {name}")
    forbidden = {".venv", "__pycache__", "build", "dist", ".idea", ".vscode"}
    suffixes = {".zip", ".rar", ".7z", ".pyc", ".pyo", ".exe", ".bin"}
    for name in git_output("ls-files", "-z").split("\0"):
        if not name:
            continue
        path = project_root / name
        if forbidden.intersection(Path(name).parts) or path.suffix in suffixes:
            errors.append(f"generated or binary file tracked: {name}")
            continue
        errors.extend(text_file_issues(path, name))
    pattern = r"[a-z]+\([a-z0-9_-]+\): .+"
    for subject in git_output("log", "--format=%s").splitlines():
        if not re.fullmatch(pattern, subject):
            errors.append(f"non-scoped commit subject: {subject}")
    return errors


def text_file_issues(path, label):
    """Check tracked text file size and the general line-length limit."""
    errors = []
    try:
        source = path.read_text(encoding="utf-8")
    except UnicodeError:
        return [f"non-UTF-8 or binary file tracked: {label}"]
    if "\0" in source:
        errors.append(f"binary file tracked: {label}")
    if len(source.splitlines()) > limits["file"]:
        errors.append(f"{label}: exceeds 1000 lines")
    general_line_limit = 120
    for number, line in enumerate(source.splitlines(), 1):
        if len(line) > general_line_limit:
            errors.append(f"{label}:{number}: exceeds 120 characters")
    return errors


def main():
    """Run all formatting checks and return a nonzero status on failures."""
    paths = python_files()
    errors = repository_issues()
    for path in paths:
        source = path.read_text(encoding="utf-8")
        label = str(path.relative_to(project_root))
        errors.extend(source_issues(source, label))
    style = pycodestyle.StyleGuide(max_line_length=limits["line"])
    report = style.check_files([str(path) for path in paths])
    for error in errors:
        print(error)
    if errors or report.total_errors:
        return 1
    print("Quality checks passed: naming, PEP8, docstrings, limits, Git.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
