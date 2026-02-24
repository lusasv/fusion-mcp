"""PO Skills - Product Owner Domain."""

from __future__ import annotations

from pathlib import Path

from fastmcp import Context, FastMCP

from .base import Skill, skill


@skill(
    "requirements_analyzer", "po", "Extracts and clarifies requirements from informal descriptions"
)
class RequirementsAnalyzer(Skill):
    """Analisa requisitos informais e extrai a essência."""

    name = "requirements_analyzer"
    domain = "po"
    description = "Extracts and clarifies requirements from informal descriptions"

    def register_tools(self, mcp: FastMCP) -> None:
        @mcp.tool(
            name="analyze_requirements",
            description="Analyze informal requirements and extract key information",
        )
        async def analyze_requirements(
            description: str,
            context: str = "",
            ctx: Context = None,
        ) -> dict:
            """Analisa requisitos informais."""
            prompt = f"""Analyze this requirements description and extract:

**Requirements:**
{description}

**Context (optional):**
{context}

Provide:
1. **Problem Statement** - What problem are we solving?
2. **Stakeholders** - Who benefits?
3. **Core Requirements** - 3-5 key requirements
4. **Success Criteria** - How do we know it's done?
5. **Risks/Assumptions** - What might go wrong?"""

            result = await ctx.sample(prompt, max_tokens=1500)
            return {"analysis": str(result), "raw_requirements": description}

        @mcp.tool(
            name="clarify_ambiguity", description="Find and resolve ambiguities in requirements"
        )
        async def clarify_ambiguity(
            requirements: str,
            ctx: Context = None,
        ) -> dict:
            """Identifica ambiguidades."""
            prompt = f"""Find ambiguities in these requirements:

{requirements}

For each ambiguity:
1. What could it mean?
2. What clarification is needed?
3. Suggest a clarification."""

            result = await ctx.sample(prompt, max_tokens=1000)
            return {"clarifications": str(result)}


@skill("story_writer", "po", "Creates well-structured user stories")
class StoryWriter(Skill):
    """Escreve user stories estruturadas."""

    name = "story_writer"
    domain = "po"
    description = "Creates well-structured user stories"

    def register_tools(self, mcp: FastMCP) -> None:
        @mcp.tool(name="write_user_story", description="Create a user story from requirements")
        async def write_user_story(
            feature: str,
            role: str = "",
            ctx: Context = None,
        ) -> dict:
            """Cria user story."""
            prompt = f"""Create a well-structured user story:

**Feature:** {feature}
**Role (if specified):** {role}

Include:
1. Title (short, clear)
2. As a [role]
3. I want [action]
4. So that [benefit]
5. Background (optional)
6. Acceptance Criteria (3-7, testable)
7. Priority (1-5)
8. Story Points (1,2,3,5,8,13)"""

            result = await ctx.sample(prompt, max_tokens=1500)
            return {"story": str(result), "feature": feature}

        @mcp.tool(
            name="write_acceptance_criteria",
            description="Generate acceptance criteria for a feature",
        )
        async def write_acceptance_criteria(
            feature: str,
            existing_criteria: str = "",
            ctx: Context = None,
        ) -> dict:
            """Gera acceptance criteria."""
            prompt = f"""Generate comprehensive acceptance criteria:

**Feature:** {feature}

**Existing Criteria (if any):**
{existing_criteria}

Provide:
- Functional criteria (what it must do)
- Non-functional criteria (performance, security, etc)
- Edge cases to consider
- Each criterion should be TESTABLE"""

            result = await ctx.sample(prompt, max_tokens=1200)
            return {"criteria": str(result)}


@skill("story_validator", "po", "Validates user stories for completeness")
class StoryValidator(Skill):
    """Valida user stories."""

    name = "story_validator"
    domain = "po"
    description = "Validates user stories for completeness"

    def register_tools(self, mcp: FastMCP) -> None:
        @mcp.tool(name="validate_story", description="Validate a user story for completeness")
        async def validate_story(
            story: str,
            ctx: Context = None,
        ) -> dict:
            """Valida story."""
            prompt = f"""Validate this user story:

{story}

Check for:
1. **INVEST** criteria:
   - Independent (can be done separately?)
   - Negotiable (not too prescriptive?)
   - Valuable (clear value?)
   - Estimable (can we estimate effort?)
   - Small (2-week max?)
   - Testable (can we verify it works?)

2. Missing elements?
3. Suggestions for improvement"""

            result = await ctx.sample(prompt, max_tokens=1200)
            return {"validation": str(result)}

        @mcp.tool(name="estimate_story", description="Estimate story complexity")
        async def estimate_story(
            story: str,
            ctx: Context = None,
        ) -> dict:
            """Estima complexidade."""
            prompt = f"""Estimate this story:

{story}

Provide:
1. Story Points (1,2,3,5,8,13) - with reasoning
2. Complexity factors (technical, domain knowledge, uncertainty)
3. Risks that might increase effort
4. Dependencies on other stories"""

            result = await ctx.sample(prompt, max_tokens=1000)
            return {"estimate": str(result)}
