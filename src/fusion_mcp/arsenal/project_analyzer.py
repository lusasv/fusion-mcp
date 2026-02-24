"""Project Analyzer - Ferramentas para análise de projetos."""

from __future__ import annotations

import ast
import os
from pathlib import Path
from typing import Any

from fastmcp import Context, FastMCP


def register(mcp: FastMCP) -> None:
    """Register project analysis tools."""

    @mcp.tool(name="project_structure", description="Get project directory structure")
    async def project_structure(
        root: str = ".",
        max_depth: int = 3,
        exclude: list[str] = None,
        ctx: Context = None,
    ) -> dict:
        """Get project structure as a tree."""
        exclude = exclude or [
            "__pycache__",
            ".git",
            "node_modules",
            ".venv",
            "venv",
            ".idea",
            ".vscode",
            "dist",
            "build",
            ".pytest_cache",
            ".mypy_cache",
            ".ruff_cache",
            "coverage",
            ".coverage",
        ]

        root_path = Path(root)
        if not root_path.exists():
            return {"error": "Directory not found"}

        def build_tree(path: Path, depth: int = 0) -> dict:
            if depth > max_depth:
                return {"truncated": True}

            result = {}
            try:
                for item in sorted(path.iterdir()):
                    if any(ex in item.name for ex in exclude):
                        continue

                    if item.is_dir():
                        result[item.name + "/"] = build_tree(item, depth + 1)
                    else:
                        result[item.name] = {"size": item.stat().st_size}
            except PermissionError:
                return {"error": "Permission denied"}

            return result

        structure = build_tree(root_path)

        return {
            "root": str(root_path),
            "structure": structure,
        }

    @mcp.tool(name="find_files", description="Find files by pattern")
    async def find_files(
        pattern: str = "*",
        root: str = ".",
        file_type: str = None,
        ctx: Context = None,
    ) -> list[str]:
        """Find files matching pattern."""
        root_path = Path(root)

        if file_type:
            pattern = f"*.{file_type}"

        files = []
        for f in root_path.rglob(pattern):
            if f.is_file() and "__pycache__" not in str(f):
                rel = f.relative_to(root_path)
                files.append(str(rel))

        return files[:50]

    @mcp.tool(name="analyze_imports", description="Analyze imports in a Python file")
    async def analyze_imports(
        file_path: str,
        ctx: Context = None,
    ) -> dict:
        """Analyze imports in a Python file."""
        try:
            path = Path(file_path)
            content = path.read_text()

            tree = ast.parse(content)

            imports = []
            from_imports = []

            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.append(alias.name)
                elif isinstance(node, ast.ImportFrom):
                    module = node.module or ""
                    for alias in node.names:
                        from_imports.append(f"{module}.{alias.name}" if module else alias.name)

            return {
                "file": file_path,
                "imports": imports,
                "from_imports": from_imports,
                "total_imports": len(imports) + len(from_imports),
            }
        except Exception as e:
            return {"error": str(e)}

    @mcp.tool(name="find_dependencies", description="Find all dependencies used in project")
    async def find_dependencies(
        root: str = ".",
        ctx: Context = None,
    ) -> dict:
        """Find all Python dependencies used in project."""
        root_path = Path(root)

        all_imports = set()

        for py_file in root_path.rglob("*.py"):
            if "__pycache__" in str(py_file):
                continue

            try:
                content = py_file.read_text()
                tree = ast.parse(content)

                for node in ast.walk(tree):
                    if isinstance(node, ast.Import):
                        for alias in node.names:
                            if not alias.name.startswith("_"):
                                all_imports.add(alias.name.split(".")[0])
                    elif isinstance(node, ast.ImportFrom):
                        if node.module and not node.module.startswith("_"):
                            all_imports.add(node.module.split(".")[0])
            except Exception:
                pass

        stdlib = {
            "os",
            "sys",
            "re",
            "json",
            "datetime",
            "time",
            "math",
            "random",
            "collections",
            "itertools",
            "functools",
            "operator",
            "pathlib",
            "typing",
            "abc",
            "ast",
            "inspect",
            "copy",
            "pprint",
            "logging",
        }

        third_party = all_imports - stdlib

        return {
            "total": len(all_imports),
            "third_party": sorted(third_party),
            "stdlib": sorted(all_imports & stdlib),
        }

    @mcp.tool(name="get_file_info", description="Get detailed file information")
    async def get_file_info(
        file_path: str,
        ctx: Context = None,
    ) -> dict:
        """Get file information."""
        try:
            path = Path(file_path)
            if not path.exists():
                return {"error": "File not found"}

            stat = path.stat()
            content = path.read_text(encoding="utf-8", errors="ignore")
            lines = content.splitlines()

            return {
                "path": str(path),
                "name": path.name,
                "extension": path.suffix,
                "size_bytes": stat.st_size,
                "size_formatted": self._format_size(stat.st_size),
                "lines": len(lines),
                "chars": len(content),
            }
        except Exception as e:
            return {"error": str(e)}

    @mcp.tool(name="list_functions", description="List all functions in a Python file")
    async def list_functions(
        file_path: str,
        ctx: Context = None,
    ) -> list[dict]:
        """List functions in a Python file."""
        try:
            path = Path(file_path)
            content = path.read_text()
            tree = ast.parse(content)

            functions = []
            classes = []

            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    functions.append(
                        {
                            "name": node.name,
                            "line": node.lineno,
                            "args": [arg.arg for arg in node.args.args],
                            "is_async": isinstance(node, ast.AsyncFunctionDef),
                            "decorators": [
                                d.id if isinstance(d, ast.Name) else str(d)
                                for d in node.decorator_list
                            ],
                        }
                    )
                elif isinstance(node, ast.ClassDef):
                    methods = [n.name for n in node.body if isinstance(n, ast.FunctionDef)]
                    classes.append(
                        {
                            "name": node.name,
                            "line": node.lineno,
                            "methods": methods,
                        }
                    )

            return {
                "file": file_path,
                "functions": functions,
                "classes": classes,
            }
        except Exception as e:
            return {"error": str(e)}

    @mcp.tool(name="count_lines", description="Count lines of code by file type")
    async def count_lines(
        root: str = ".",
        extensions: list[str] = None,
        ctx: Context = None,
    ) -> dict:
        """Count lines of code."""
        extensions = extensions or [".py", ".js", ".ts", ".jsx", ".tsx", ".go", ".rs"]

        root_path = Path(root)
        counts = {}

        for ext in extensions:
            total = 0
            files = 0
            for f in root_path.rglob(f"*{ext}"):
                if "__pycache__" in str(f) or "node_modules" in str(f):
                    continue
                try:
                    total += len(f.read_text().splitlines())
                    files += 1
                except Exception:
                    pass

            if files > 0:
                counts[ext] = {"files": files, "lines": total}

        return counts

    def _format_size(self, size: int) -> str:
        for unit in ["B", "KB", "MB", "GB"]:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} TB"
