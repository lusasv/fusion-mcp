"""TechLead Skills - Technical Design and Architecture Domain."""

from __future__ import annotations

from pathlib import Path

from fastmcp import Context, FastMCP

from .base import Skill, skill


@skill("design_review", "techlead", "Reviews technical designs and solutions")
class DesignReview(Skill):
    """Revisa designs técnicos."""

    name = "design_review"
    domain = "techlead"
    description = "Reviews technical designs and solutions"

    def register_tools(self, mcp: FastMCP) -> None:
        @mcp.tool(name="review_design", description="Review a technical design")
        async def review_design(
            design: str,
            context: str = "",
            ctx: Context = None,
        ) -> dict:
            """Revisa design."""
            prompt = f"""Review this technical design:

**Design:**
{design}

**Context:**
{context or "No additional context"}

Evaluate:
1. **Scalability** - Will it handle growth?
2. **Maintainability** - Easy to change later?
3. **Security** - Any vulnerabilities?
4. **Performance** - Any bottlenecks?
5. **Reliability** - Error handling, backups?
6. **Cost** - Infrastructure, development effort

Provide specific concerns and suggestions."""

            result = await ctx.sample(prompt, max_tokens=2000)
            return {"review": str(result)}

        @mcp.tool(name="review_api_design", description="Review an API design")
        async def review_api_design(
            api_spec: str,
            ctx: Context = None,
        ) -> dict:
            """Revisa API."""
            prompt = f"""Review this API design:

{api_spec}

Check:
1. RESTful conventions followed?
2. Proper HTTP methods used?
3. Error handling consistent?
4. Authentication/authorization clear?
5. Versioning strategy?
6. Documentation completeness?

Suggest improvements."""

            result = await ctx.sample(prompt, max_tokens=1500)
            return {"review": str(result)}


@skill("tradeoff_analyzer", "techlead", "Analyzes technical tradeoffs")
class TradeoffAnalyzer(Skill):
    """Analisa tradeoffs técnicos."""

    name = "tradeoff_analyzer"
    domain = "techlead"
    description = "Analyzes technical tradeoffs"

    def register_tools(self, mcp: FastMCP) -> None:
        @mcp.tool(name="analyze_tradeoff", description="Analyze tradeoffs between approaches")
        async def analyze_tradeoff(
            option_a: str,
            option_b: str,
            criteria: str = "",
            ctx: Context = None,
        ) -> dict:
            """Analisa tradeoff."""
            prompt = f"""Analyze tradeoffs between these options:

**Option A:**
{option_a}

**Option B:**
{option_b}

**Decision Criteria:**
{criteria or "Consider: development time, maintainability, performance, cost, scalability"}

For each criterion, compare:
- How does A perform?
- How does B perform?

Recommend one option with reasoning."""

            result = await ctx.sample(prompt, max_tokens=1500)
            return {"analysis": str(result)}

        @mcp.tool(name="should_i_microservices", description="Decide monolith vs microservices")
        async def should_i_microservices(
            context: str,
            ctx: Context = None,
        ) -> dict:
            """Decide monolith vs microservices."""
            prompt = f"""Help decide between monolith and microservices:

**Context:**
{context}

Consider:
1. Team size and structure
2. Deployment complexity tolerance
3. Scaling requirements
4. Development speed priority
5. Operational overhead

Recommend with specific reasoning for this case."""

            result = await ctx.sample(prompt, max_tokens=1200)
            return {"recommendation": str(result)}


@skill("pattern_recommender", "techlead", "Recommends design patterns")
class PatternRecommender(Skill):
    """Recomenda padrões de design."""

    name = "pattern_recommender"
    domain = "techlead"
    description = "Recommends design patterns for the context"

    def register_tools(self, mcp: FastMCP) -> None:
        @mcp.tool(name="recommend_patterns", description="Recommend design patterns")
        async def recommend_patterns(
            problem: str,
            language: str = "",
            ctx: Context = None,
        ) -> dict:
            """Recomenda padrões."""
            prompt = f"""Recommend design patterns for this problem:

**Problem:**
{problem}

**Language/Framework:**
{language or "Not specified"}

Suggest:
1. Primary pattern(s) to use
2. How to apply them
3. Alternatives considered
4. Code examples if helpful"""

            result = await ctx.sample(prompt, max_tokens=1500)
            return {"patterns": str(result)}

        @mcp.tool(name="antipattern_detector", description="Detect antipatterns in code")
        async def antipattern_detector(
            code: str,
            language: str = "",
            ctx: Context = None,
        ) -> dict:
            """Detecta antipadrões."""
            prompt = f"""Analyze this code for antipatterns:

**Code:**
```{language}
{code}
```

Identify:
1. Antipatterns present
2. Why each is problematic
3. How to refactor
4. Better alternatives"""

            result = await ctx.sample(prompt, max_tokens=1500)
            return {"antipatterns": str(result)}
