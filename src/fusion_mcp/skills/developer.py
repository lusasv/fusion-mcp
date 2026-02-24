"""Developer Skills - Code Analysis and Implementation Domain."""

from __future__ import annotations

import ast
from pathlib import Path

from fastmcp import Context, FastMCP

from .base import Skill, skill


@skill("code_reader", "developer", "Explains code in plain language")
class CodeReader(Skill):
    """Explica código em linguagem natural."""

    name = "code_reader"
    domain = "developer"
    description = "Explains code in plain language"

    def register_tools(self, mcp: FastMCP) -> None:
        @mcp.tool(name="explain_code", description="Explain code in plain language")
        async def explain_code(
            file_path: str = "",
            code: str = "",
            ctx: Context = None,
        ) -> dict:
            """Explica código."""
            if file_path:
                try:
                    content = Path(file_path).read_text()
                except Exception as e:
                    return {"error": str(e)}
            else:
                content = code

            prompt = f"""Explain this code in plain language:

```{self._detect_lang(file_path)}
{content}
```

Provide:
1. What it does (summary)
2. How it works (step by step)
3. Key concepts for someone learning"""

            result = await ctx.sample(prompt, max_tokens=1500)
            return {"explanation": str(result)}

        @mcp.tool(name="explain_function", description="Explain a specific function")
        async def explain_function(
            code: str,
            function_name: str,
            ctx: Context = None,
        ) -> dict:
            """Explica função específica."""
            prompt = f"""Explain this function in detail:

**Function:** {function_name}

```{self._detect_lang("")}
{code}
```

Cover:
1. Purpose
2. Parameters
3. Return value
4. Edge cases
5. Example usage"""

            result = await ctx.sample(prompt, max_tokens=1000)
            return {"explanation": str(result)}

    def _detect_lang(self, path: str) -> str:
        if not path:
            return "python"
        ext = Path(path).suffix.lower()
        langs = {
            ".py": "python",
            ".js": "javascript",
            ".ts": "typescript",
            ".go": "go",
            ".rs": "rust",
        }
        return langs.get(ext, "python")


@skill("impact_analyzer", "developer", "Analyzes code change impact")
class ImpactAnalyzer(Skill):
    """Analisa impacto de mudanças."""

    name = "impact_analyzer"
    domain = "developer"
    description = "Analyzes code change impact"

    def register_tools(self, mcp: FastMCP) -> None:
        @mcp.tool(name="analyze_impact", description="Analyze impact of proposed changes")
        async def analyze_impact(
            file_path: str,
            change_description: str,
            ctx: Context = None,
        ) -> dict:
            """Analisa impacto."""
            try:
                content = Path(file_path).read_text()
            except Exception as e:
                return {"error": str(e)}

            prompt = f"""Analyze the impact of this change:

**File:** {file_path}
**Change:** {change_description}

**Current Code:**
```{self._detect_lang(file_path)}
{content[:2000]}
```

Provide:
1. What will break?
2. What needs to be updated?
3. Side effects?
4. Tests to update?"""

            result = await ctx.sample(prompt, max_tokens=1500)
            return {"impact": str(result)}

        @mcp.tool(
            name="find_function_dependencies",
            description="Find what functions are defined in a file",
        )
        async def find_function_dependencies(
            file_path: str,
            function_name: str = "",
            ctx: Context = None,
        ) -> dict:
            """Encontra dependências."""
            content = Path(file_path).read_text()
            tree = ast.parse(content)

            funcs = []
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    funcs.append(node.name)

            return {
                "file": file_path,
                "functions": funcs,
                "function_name": function_name,
                "note": "Use grep to find usages across codebase",
            }

    def _detect_lang(self, path: str) -> str:
        ext = Path(path).suffix.lower()
        langs = {".py": "python", ".js": "javascript", ".ts": "typescript"}
        return langs.get(ext, "text")


@skill("safe_refactor", "developer", "Suggests safe refactoring")
class SafeRefactor(Skill):
    """Sugere refatorações seguras."""

    name = "safe_refactor"
    domain = "developer"
    description = "Suggests safe refactoring"

    def register_tools(self, mcp: FastMCP) -> None:
        @mcp.tool(name="suggest_refactor", description="Suggest safe refactoring")
        async def suggest_refactor(
            code: str,
            goal: str = "",
            ctx: Context = None,
        ) -> dict:
            """Sugere refatoração."""
            prompt = f"""Suggest safe refactoring:

**Goal:** {goal or "Improve code quality"}

**Current Code:**
```{self._detect_lang("")}
{code}
```

Provide:
1. Issues with current code
2. Refactoring steps (in order)
3. Each step should be small and safe
4. How to verify after each step"""

            result = await ctx.sample(prompt, max_tokens=1500)
            return {"suggestions": str(result)}

        @mcp.tool(name="rename_suggestions", description="Suggest better naming")
        async def rename_suggestions(
            code: str,
            ctx: Context = None,
        ) -> dict:
            """Sugere nomes melhores."""
            prompt = f"""Suggest better names:

```{self._detect_lang("")}
{code}
```

Suggest better names for:
1. Variables
2. Functions
3. Classes

Explain why each is better."""

            result = await ctx.sample(prompt, max_tokens=1000)
            return {"suggestions": str(result)}

    def _detect_lang(self, path: str) -> str:
        return "python"


@skill("error_explainer", "developer", "Explains errors and suggests fixes")
class ErrorExplainer(Skill):
    """Explica erros e sugere correções."""

    name = "error_explainer"
    domain = "developer"
    description = "Explains errors and suggests fixes"

    def register_tools(self, mcp: FastMCP) -> None:
        @mcp.tool(name="explain_error", description="Explain an error message")
        async def explain_error(
            error: str,
            code: str = "",
            ctx: Context = None,
        ) -> dict:
            """Explica erro."""
            prompt = f"""Explain this error:

**Error:**
```
{error}
```

**Code (if relevant):**
```{self._detect_lang("")}
{code[:1000]}
```

Explain:
1. What it means in plain language
2. Why it happens
3. How to fix
4. How to prevent"""

            result = await ctx.sample(prompt, max_tokens=1200)
            return {"explanation": str(result)}

        @mcp.tool(name="fix_bug", description="Suggest fix for a bug")
        async def fix_bug(
            description: str,
            code: str,
            ctx: Context = None,
        ) -> dict:
            """Sugere correção."""
            prompt = f"""Suggest a fix:

**Bug Description:** {description}

**Code:**
```{self._detect_lang("")}
{code[:2000]}
```

Provide:
1. Root cause
2. The fix (with code)
3. How to test"""

            result = await ctx.sample(prompt, max_tokens=1500)
            return {"fix": str(result)}

    def _detect_lang(self, path: str) -> str:
        return "python"
