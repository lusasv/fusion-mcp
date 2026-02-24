"""QA Skills - Testing and Quality Assurance Domain."""

from __future__ import annotations

import ast
from pathlib import Path

from fastmcp import Context, FastMCP

from .base import Skill, skill


@skill("coverage_analyzer", "qa", "Analyzes test coverage")
class CoverageAnalyzer(Skill):
    """Analisa cobertura de testes."""

    name = "coverage_analyzer"
    domain = "qa"
    description = "Analyzes test coverage gaps"

    def register_tools(self, mcp: FastMCP) -> None:
        @mcp.tool(name="analyze_coverage", description="Analyze test coverage gaps")
        async def analyze_coverage(
            file_path: str,
            test_files: list[str] = None,
            ctx: Context = None,
        ) -> dict:
            """Analisa cobertura."""
            try:
                code = Path(file_path).read_text()
            except Exception as e:
                return {"error": str(e)}

            prompt = f"""Analyze test coverage for:

**Code File:** {file_path}

**Code:**
```{self._detect_lang(file_path)}
{code[:2500]}
```

Provide:
1. What's tested
2. What's NOT tested
3. High-priority gaps to cover
4. Suggested test cases"""

            result = await ctx.sample(prompt, max_tokens=1500)
            return {"analysis": str(result)}

        @mcp.tool(name="find_untested_functions", description="Find functions without tests")
        async def find_untested_functions(
            code_dir: str,
            test_dir: str = "",
            ctx: Context = None,
        ) -> dict:
            """Encontra funções sem teste."""
            code_path = Path(code_dir)
            test_files = list(code_path.rglob("*.py"))

            funcs = set()
            for f in code_path.glob("*.py"):
                if "test" not in f.name:
                    try:
                        content = f.read_text()
                        tree = ast.parse(content)
                        for node in ast.walk(tree):
                            if isinstance(node, ast.FunctionDef):
                                funcs.add(node.name)
                    except:
                        pass

            return {
                "total_functions": len(funcs),
                "functions": list(funcs)[:50],
                "note": "Cross-reference with test files for untested",
            }

    def _detect_lang(self, path: str) -> str:
        ext = Path(path).suffix.lower()
        langs = {".py": "python", ".js": "javascript", ".ts": "typescript"}
        return langs.get(ext, "text")


@skill("test_planner", "qa", "Plans test cases")
class TestPlanner(Skill):
    """Planeja casos de teste."""

    name = "test_planner"
    domain = "qa"
    description = "Plans comprehensive test cases"

    def register_tools(self, mcp: FastMCP) -> None:
        @mcp.tool(name="plan_tests", description="Plan test cases for a feature")
        async def plan_tests(
            feature: str,
            code: str = "",
            ctx: Context = None,
        ) -> dict:
            """Planeja testes."""
            prompt = f"""Plan comprehensive tests for:

**Feature:** {feature}

**Code (if available):**
```{self._detect_lang("")}
{code[:2000]}
```

Provide:
1. Unit tests needed
2. Integration tests needed
3. E2E scenarios
4. Edge cases
5. Negative tests
6. Test data requirements"""

            result = await ctx.sample(prompt, max_tokens=1500)
            return {"test_plan": str(result)}

        @mcp.tool(name="generate_test_cases", description="Generate test cases from code")
        async def generate_test_cases(
            code: str,
            test_type: str = "unit",
            ctx: Context = None,
        ) -> dict:
            """Gera casos de teste."""
            prompt = f"""Generate {test_type} test cases for:

```{self._detect_lang("")}
{code[:2000]}
```

Provide:
1. Test structure
2. Test cases (at least 5)
3. Each with: setup, action
4. Edge, assertion cases to cover"""

            result = await ctx.sample(prompt, max_tokens=1500)
            return {"test_cases": str(result)}

    def _detect_lang(self, path: str) -> str:
        return "python"


@skill("edge_case_finder", "qa", "Finds edge cases")
class EdgeCaseFinder(Skill):
    """Encontra edge cases."""

    name = "edge_case_finder"
    domain = "qa"
    description = "Finds edge cases and boundary conditions"

    def register_tools(self, mcp: FastMCP) -> None:
        @mcp.tool(name="find_edge_cases", description="Find edge cases for a feature")
        async def find_edge_cases(
            feature: str,
            code: str = "",
            ctx: Context = None,
        ) -> dict:
            """Encontra edge cases."""
            prompt = f"""Find edge cases for:

**Feature:** {feature}

**Code (if available):**
```{self._detect_lang("")}
{code[:1500]}
```

Consider:
1. Empty/null inputs
2. Maximum values
3. Minimum values
4. Special characters
5. Race conditions
6. Time-based issues
7. Concurrency

List each edge case with expected behavior."""

            result = await ctx.sample(prompt, max_tokens=1500)
            return {"edge_cases": str(result)}

        @mcp.tool(name="fuzz_testing", description="Suggest fuzz testing approach")
        async def fuzz_testing(
            function_code: str,
            ctx: Context = None,
        ) -> dict:
            """Sugere fuzz testing."""
            prompt = f"""Suggest fuzz testing approach:

```{self._detect_lang("")}
{function_code}
```

Provide:
1. Input types to fuzz
2. Expected crashes/bugs
3. Fuzzing strategy
4. Tools to use"""

            result = await ctx.sample(prompt, max_tokens=1000)
            return {"fuzz_suggestions": str(result)}

    def _detect_lang(self, path: str) -> str:
        return "python"


@skill("security_auditor", "qa", "Security testing and auditing")
class SecurityAuditor(Skill):
    """Auditoria de segurança."""

    name = "security_auditor"
    domain = "qa"
    description = "Security testing and vulnerability detection"

    def register_tools(self, mcp: FastMCP) -> None:
        @mcp.tool(name="audit_security", description="Audit code for security issues")
        async def audit_security(
            code: str,
            language: str = "",
            ctx: Context = None,
        ) -> dict:
            """Audita segurança."""
            prompt = f"""Security audit for:

```{language or "python"}
{code[:2500]}
```

Check for:
1. SQL injection
2. XSS vulnerabilities
3. Authentication issues
4. Authorization flaws
5. Data exposure
6. Cryptography issues
7. Input validation

For each issue: severity, location, fix."""

            result = await ctx.sample(prompt, max_tokens=2000)
            return {"audit": str(result)}

        @mcp.tool(name="check_dependencies", description="Check for vulnerable dependencies")
        async def check_dependencies(
            file_path: str = "requirements.txt",
            ctx: Context = None,
        ) -> dict:
            """Verifica dependências."""
            try:
                deps = Path(file_path).read_text()
            except Exception as e:
                return {"error": str(e)}

            prompt = f"""Analyze these dependencies for known vulnerabilities:

{deps}

Provide:
1. Known CVEs
2. Recommended updates
3. Alternatives if unmaintained"""

            result = await ctx.sample(prompt, max_tokens=1200)
            return {"analysis": str(result)}
