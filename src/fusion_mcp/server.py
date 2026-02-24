"""
Fusion MCP Server - Skills especializadas por domínio
─────────────────────────────────────────────────────────────────────────────
Skills para PO, TechLead, Developer e QA usando ctx.sample().

Skills PO:
  • requirements_analyzer - Extrai requisitos de descrições informais
  • story_writer - Cria user stories estruturadas
  • story_validator - Valida stories para completude

Skills TechLead:
  • design_review - Revisa designs técnicos
  • tradeoff_analyzer - Analisa tradeoffs técnicos
  • pattern_recommender - Recomenda padrões de design

Skills Developer:
  • code_reader - Explica código em linguagem natural
  • impact_analyzer - Analisa impacto de mudanças
  • safe_refactor - Sugere refatorações seguras
  • error_explainer - Explica erros e sugere correções

Skills QA:
  • coverage_analyzer - Analisa gaps de cobertura
  • test_planner - Planeja casos de teste
  • edge_case_finder - Encontra edge cases
  • security_auditor - Auditoria de segurança

Usage:
  uv run fusion-mcp         # stdio
  uv run fusion-mcp http    # HTTP
"""

from __future__ import annotations

import logging
import sys

from fastmcp import FastMCP

from .config import settings

logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%H:%M:%S",
    stream=sys.stderr,
)
logger = logging.getLogger(__name__)


mcp = FastMCP(
    name=settings.server_name,
    instructions="""
You are connected to **Fusion MCP** — specialized skills for software development.

## PO Skills (Product Owner)

### analyze_requirements
Analisa requisitos informais e extrai informações-chave.
- Inputs: description, context (optional)

### write_user_story
Cria user story estruturada com AC.
- Inputs: feature, role (optional)

### validate_story
Valida story contra critérios INVEST.
- Inputs: story

### estimate_story
Estima complexidade e pontos de história.
- Inputs: story

## TechLead Skills

### review_design
Revisa design técnico.
- Inputs: design, context

### review_api_design
Revisa design de API REST.
- Inputs: api_spec

### analyze_tradeoff
Analisa tradeoffs entre abordagens.
- Inputs: option_a, option_b, criteria

### should_i_microservices
Decide monolith vs microservices.
- Inputs: context

### recommend_patterns
Recomenda padrões de design.
- Inputs: problem, language

### antipattern_detector
Detecta antipadrões no código.
- Inputs: code, language

## Developer Skills

### explain_code
Explica código em linguagem natural.
- Inputs: file_path ou code

### explain_function
Explica função específica.
- Inputs: code, function_name

### analyze_impact
Analisa impacto de mudanças.
- Inputs: file_path, change_description

### suggest_refactor
Sugere refatoração segura.
- Inputs: code, goal

### explain_error
Explica erro em linguagem simples.
- Inputs: error, code (optional)

### fix_bug
Sugere correção de bug.
- Inputs: description, code

## QA Skills

### analyze_coverage
Analisa gaps de cobertura de testes.
- Inputs: file_path, test_files

### plan_tests
Planeja casos de teste.
- Inputs: feature, code

### generate_test_cases
Gera casos de teste.
- Inputs: code, test_type

### find_edge_cases
Encontra edge cases.
- Inputs: feature, code

### audit_security
Audita código para vulnerabilidades.
- Inputs: code, language

### check_dependencies
Verifica vulnerabilidades em dependências.
- Inputs: file_path
""",
)


# ──────────────────────────────────────────────
# Register Skills + Arsenal
# ──────────────────────────────────────────────

from .skills import (
    RequirementsAnalyzer,
    StoryWriter,
    StoryValidator,
    DesignReview,
    TradeoffAnalyzer,
    PatternRecommender,
    CodeReader,
    ImpactAnalyzer,
    SafeRefactor,
    ErrorExplainer,
    CoverageAnalyzer,
    TestPlanner,
    EdgeCaseFinder,
    SecurityAuditor,
)
from .arsenal import git_ops, project_analyzer

skill_classes = [
    RequirementsAnalyzer(),
    StoryWriter(),
    StoryValidator(),
    DesignReview(),
    TradeoffAnalyzer(),
    PatternRecommender(),
    CodeReader(),
    ImpactAnalyzer(),
    SafeRefactor(),
    ErrorExplainer(),
    CoverageAnalyzer(),
    TestPlanner(),
    EdgeCaseFinder(),
    SecurityAuditor(),
]

for skill in skill_classes:
    skill.register_tools(mcp)

# Register arsenal tools
git_ops.register(mcp)
project_analyzer.register(mcp)


# ──────────────────────────────────────────────
# Entry point
# ──────────────────────────────────────────────


def main() -> None:
    transport = "stdio"
    host = "0.0.0.0"
    port = 8000

    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()
        if arg in ("http", "sse", "streamable-http"):
            transport = arg if arg != "http" else "streamable-http"
            logger.info(f"Starting Fusion MCP via {transport} on {host}:{port}")
        elif arg == "stdio":
            transport = "stdio"

    if transport == "stdio":
        logger.info("Starting Fusion MCP via stdio")
        mcp.run(transport="stdio")
    else:
        mcp.run(transport=transport, host=host, port=port)


if __name__ == "__main__":
    main()
