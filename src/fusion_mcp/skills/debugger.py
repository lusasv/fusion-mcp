"""Debugger Skill - Diagnostica e sugere correções para bugs."""

from __future__ import annotations

import logging
import re
from pathlib import Path
from typing import Any

from fastmcp import Context, FastMCP

from ..core.skill_base import Skill, SkillContext

logger = logging.getLogger(__name__)


class DebuggerSkill(Skill):
    """Diagnostica bugs e sugere correções."""

    name = "debugger"
    description = "Diagnoses bugs and suggests fixes"

    async def initialize(self) -> None:
        self._initialized = True

    def get_system_prompt(self) -> str:
        return """You are an expert debugger. Your role is to:
1. Analyze error messages and stack traces
2. Identify the root cause of bugs
3. Understand the code flow that led to the issue
4. Suggest concrete fixes with code examples
5. Recommend tests to prevent regression

Always explain WHY the bug happens, not just how to fix it."""

    def register_tools(self, mcp: FastMCP) -> None:
        @mcp.tool(name="debug_error", description="Analyze an error message and suggest fixes")
        async def debug_error(
            error_message: str,
            stack_trace: str = "",
            related_code: str = "",
            ctx: Context = None,
        ) -> dict:
            """
            Debug an error with context.

            Args:
                error_message: The error message
                stack_trace: Optional stack trace
                related_code: Optional related code snippet
            """
            await ctx.info(f"Debugging error: {error_message[:100]}...")

            prompt = f"""Debug this error:

**Error Message:**
```
{error_message}
```

**Stack Trace:**
```
{stack_trace}
```

**Related Code:**
```
{related_code}
```

Provide:
1. Root cause analysis (why it happened)
2. Suggested fix with code
3. How to prevent this bug in the future
4. Related code areas that might need attention"""

            result = await ctx.sample(
                prompt,
                system_prompt=self.get_system_prompt(),
                max_tokens=2000,
            )

            return {
                "error": error_message,
                "analysis": str(result),
            }

        @mcp.tool(name="debug_file", description="Analyze a file for potential bugs and issues")
        async def debug_file(
            file_path: str,
            error_description: str = "",
            ctx: Context = None,
        ) -> dict:
            """
            Analyze a file for potential bugs.

            Args:
                file_path: Path to the file
                error_description: Optional description of what's not working
            """
            try:
                path = Path(file_path)
                if not path.exists():
                    return {"error": f"File not found: {file_path}"}

                content = path.read_text(encoding="utf-8")
                language = self._detect_language(file_path)

                await ctx.info(f"Analyzing {file_path} for bugs...")

                prompt = f"""Analyze this {language} code for potential bugs:

**File:** {file_path}
**Context:** {error_description or "No specific error, general review"}

```{language}
{content[:4000]}
```

Identify:
1. Potential bugs (logic errors, null pointers, race conditions)
2. Edge cases that might fail
3. Error handling issues
4. Memory/concurrency problems

For each issue, explain WHY it's a problem and suggest a fix."""

                result = await ctx.sample(
                    prompt,
                    system_prompt=self.get_system_prompt(),
                    max_tokens=3000,
                )

                return {
                    "file": file_path,
                    "analysis": str(result),
                }

            except Exception as e:
                return {"error": str(e)}

        @mcp.tool(
            name="explain_error", description="Explain what an error message means in plain terms"
        )
        async def explain_error(
            error_message: str,
            ctx: Context = None,
        ) -> dict:
            """
            Explain an error message.

            Args:
                error_message: The error message to explain
            """
            prompt = f"""Explain this error message in plain terms:

```
{error_message}
```

Provide:
1. What the error means in simple language
2. Common causes
3. How to fix it
4. Related errors to watch for"""

            result = await ctx.sample(prompt, max_tokens=1000)

            return {
                "error": error_message,
                "explanation": str(result),
            }

    def _detect_language(self, file_path: str) -> str:
        ext = Path(file_path).suffix.lower()
        lang_map = {
            ".py": "python",
            ".js": "javascript",
            ".ts": "typescript",
            ".go": "go",
            ".rs": "rust",
            ".java": "java",
        }
        return lang_map.get(ext, "text")
