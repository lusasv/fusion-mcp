"""Code Analyzer Skill - Analisa código existente e sugere melhorias."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any

from fastmcp import Context, FastMCP

from ..core.skill_base import Skill, SkillContext, skill

logger = logging.getLogger(__name__)


@skill("code-analyzer", "Analyzes code for issues, complexity, and improvements")
class CodeAnalyzerSkill(Skill):
    """Analisa código existente e fornece insights detalhados."""

    name = "code-analyzer"
    description = "Analyzes code for issues, complexity, and improvements"

    async def initialize(self) -> None:
        self._initialized = True

    def get_system_prompt(self) -> str:
        return """You are an expert code analyzer. Your role is to:
1. Understand what the code does
2. Identify potential bugs, issues, or anti-patterns
3. Measure complexity and maintainability
4. Suggest concrete improvements
5. Identify security vulnerabilities

Provide detailed, actionable feedback with code references."""

    def register_tools(self, mcp: FastMCP) -> None:
        @mcp.tool(
            name="analyze_code",
            description="Analyze a code file for issues, complexity, and improvements",
        )
        async def analyze_code(
            file_path: str,
            focus_areas: list[str] = None,
            ctx: Context = None,
        ) -> dict:
            """
            Analyze a code file in depth.

            Args:
                file_path: Path to the file to analyze
                focus_areas: Optional focus areas (bugs, security, performance, style)
            """
            try:
                path = Path(file_path)
                if not path.exists():
                    return {"error": f"File not found: {file_path}"}

                content = path.read_text(encoding="utf-8")
                language = self._detect_language(file_path)

                await ctx.info(f"Analyzing {file_path}...")

                prompt = self._build_analysis_prompt(
                    file_path, content, language, focus_areas or []
                )

                result = await ctx.sample(
                    prompt,
                    system_prompt=self.get_system_prompt(),
                    max_tokens=3000,
                )

                metrics = self._calculate_metrics(content, language)

                return {
                    "file": file_path,
                    "language": language,
                    "analysis": str(result),
                    "metrics": metrics,
                    "lines": len(content.splitlines()),
                }

            except Exception as e:
                return {"error": str(e)}

        @mcp.tool(name="analyze_directory", description="Analyze all code files in a directory")
        async def analyze_directory(
            directory: str = ".",
            exclude_patterns: list[str] = None,
            ctx: Context = None,
        ) -> dict:
            """
            Analyze all code files in a directory.

            Args:
                directory: Directory to analyze
                exclude_patterns: Patterns to exclude (e.g., ["__pycache__", "node_modules"])
            """
            exclude = exclude_patterns or [
                "__pycache__",
                "node_modules",
                ".venv",
                ".git",
                "dist",
                "build",
            ]

            files = []
            dir_path = Path(directory)

            for ext in ["*.py", "*.js", "*.ts", "*.tsx", "*.jsx", "*.go", "*.rs", "*.java"]:
                files.extend(dir_path.rglob(ext))

            files = [f for f in files if not any(ex in str(f) for ex in exclude)]
            files = files[:20]

            if not files:
                return {"error": "No code files found"}

            await ctx.info(f"Analyzing {len(files)} files...")

            summaries = []
            for f in files[:10]:
                try:
                    content = f.read_text(encoding="utf-8")
                    lang = self._detect_language(str(f))

                    prompt = f"""Analyze this {lang} file briefly ({f.name}):

``` {lang}
{content[:1500]}
```

Provide:
1. One-line summary of what it does
2. Any obvious issues (1-2 sentences)"""

                    result = await ctx.sample(prompt, max_tokens=500)
                    summaries.append(
                        {
                            "file": str(f),
                            "summary": str(result),
                        }
                    )
                except Exception:
                    pass

            return {
                "files_analyzed": len(files),
                "summaries": summaries,
                "recommendation": "Use analyze_code on specific files for detailed analysis",
            }

        @mcp.tool(
            name="find_code_issues", description="Find common code issues in a file or directory"
        )
        async def find_code_issues(
            file_path: str = "",
            directory: str = ".",
            issue_types: list[str] = None,
            ctx: Context = None,
        ) -> dict:
            """
            Find specific types of code issues.

            Args:
                file_path: Specific file to check
                directory: Directory to scan
                issue_types: Types to find (todos, fixmes, bugs, security, performance)
            """
            issues = issue_types or ["todo", "fixme", "bug", "security", "performance"]

            results = {}

            if file_path:
                path = Path(file_path)
                if path.exists():
                    content = path.read_text()
                    results[file_path] = self._find_issues_in_content(content, issues)

            if directory:
                dir_path = Path(directory)
                for ext in ["*.py", "*.js", "*.ts"]:
                    for f in dir_path.rglob(ext):
                        if "__pycache__" not in str(f):
                            try:
                                content = f.read_text()
                                found = self._find_issues_in_content(content, issues)
                                if found:
                                    results[str(f)] = found
                            except Exception:
                                pass

            return {
                "issues_found": sum(len(v) for v in results.values()),
                "issues": results,
            }

    def _detect_language(self, file_path: str) -> str:
        """Detect programming language from file extension."""
        ext = Path(file_path).suffix.lower()
        lang_map = {
            ".py": "python",
            ".js": "javascript",
            ".ts": "typescript",
            ".tsx": "typescript",
            ".jsx": "javascript",
            ".go": "go",
            ".rs": "rust",
            ".java": "java",
            ".cs": "csharp",
            ".rb": "ruby",
            ".php": "php",
            ".swift": "swift",
            ".kt": "kotlin",
        }
        return lang_map.get(ext, "unknown")

    def _build_analysis_prompt(
        self, file_path: str, content: str, language: str, focus_areas: list[str]
    ) -> str:
        """Build analysis prompt with optional focus areas."""
        focus = ""
        if focus_areas:
            focus = f"\n\nFocus especially on: {', '.join(focus_areas)}"

        return f"""Analyze this {language} file: {file_path}

```{language}
{content[:4000]}
```

Provide a detailed analysis including:
1. What the code does (summary)
2. Potential bugs or logic errors
3. Code quality issues
4. Security concerns
5. Performance suggestions
6. Recommended improvements{focus}"""

    def _calculate_metrics(self, content: str, language: str) -> dict:
        """Calculate basic code metrics."""
        lines = content.splitlines()
        code_lines = [l for l in lines if l.strip() and not l.strip().startswith("#")]
        blank_lines = len([l for l in lines if not l.strip()])

        return {
            "total_lines": len(lines),
            "code_lines": len(code_lines),
            "blank_lines": blank_lines,
            "avg_line_length": sum(len(l) for l in lines) / len(lines) if lines else 0,
        }

    def _find_issues_in_content(self, content: str, issue_types: list[str]) -> list[dict]:
        """Find specific issues in code content."""
        results = []
        keywords = {
            "todo": ["TODO", "FIXME", "XXX", "HACK"],
            "bug": ["bug", "fix", "error", "wrong"],
            "security": ["password", "secret", "token", "api_key", "credential"],
            "performance": ["slow", "bottleneck", "n+1", "memory leak"],
        }

        lines = content.splitlines()
        for i, line in enumerate(lines, 1):
            lower = line.lower()
            for issue_type in issue_types:
                if issue_type in keywords:
                    for kw in keywords[issue_type]:
                        if kw.lower() in lower and "#" in line:
                            results.append(
                                {
                                    "line": i,
                                    "type": issue_type,
                                    "content": line.strip(),
                                }
                            )
                            break

        return results
