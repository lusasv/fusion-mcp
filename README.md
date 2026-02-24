# Fusion MCP

Specialized skills for software development using MCP and LLM sampling.

Built with [FastMCP](https://gofastmcp.com). Uses the MCP client's LLM via `ctx.sample()` — **no API key required**.

---

## What is this?

A collection of **specialized skills** that use LLM sampling to help with different phases of software development:

- **PO Skills** — Requirements analysis, user stories, validation
- **TechLead Skills** — Design review, tradeoffs, patterns
- **Developer Skills** — Code explanation, impact analysis, refactoring
- **QA Skills** — Coverage analysis, test planning, security auditing
- **Arsenal** — Practical git and project analysis tools

---

## Skills

### PO (Product Owner)

| Tool | Description |
|------|-------------|
| `analyze_requirements` | Extract key info from informal requirements |
| `write_user_story` | Create structured user stories with AC |
| `write_acceptance_criteria` | Generate testable acceptance criteria |
| `validate_story` | Validate against INVEST criteria |
| `estimate_story` | Estimate complexity and story points |

### TechLead

| Tool | Description |
|------|-------------|
| `review_design` | Review technical designs |
| `review_api_design` | Review REST API designs |
| `analyze_tradeoff` | Analyze tradeoffs between approaches |
| `should_i_microservices` | Decide monolith vs microservices |
| `recommend_patterns` | Recommend design patterns |
| `antipattern_detector` | Detect code antipatterns |

### Developer

| Tool | Description |
|------|-------------|
| `explain_code` | Explain code in plain language |
| `explain_function` | Explain specific functions |
| `analyze_impact` | Analyze change impact |
| `suggest_refactor` | Suggest safe refactoring |
| `explain_error` | Explain errors in simple terms |
| `fix_bug` | Suggest bug fixes |

### QA

| Tool | Description |
|------|-------------|
| `analyze_coverage` | Analyze test coverage gaps |
| `plan_tests` | Plan comprehensive test cases |
| `generate_test_cases` | Generate test cases |
| `find_edge_cases` | Find edge cases and boundaries |
| `audit_security` | Audit code for vulnerabilities |
| `check_dependencies` | Check for vulnerable dependencies |

### Arsenal (Practical Tools)

| Tool | Description |
|------|-------------|
| `git_status` | Git status with file counts |
| `git_log_short` | Recent commits |
| `git_branches` | List branches |
| `git_file_history` | File change history |
| `git_find_commit` | Find commits with string |
| `project_structure` | Directory tree |
| `find_files` | Find files by pattern |
| `analyze_imports` | Python imports analysis |
| `find_dependencies` | All dependencies used |
| `list_functions` | Functions and classes |
| `count_lines` | Lines of code metrics |

---

## Usage

```bash
# Run the server
uv run fusion-mcp

# Or HTTP mode
uv run fusion-mcp http
```

---

## Add to OpenCode

Create `opencode.json` in your project:

```json
{
  "mcp": {
    "fusion": {
      "type": "local",
      "command": ["uv", "--directory", "/path/to/fusion-mcp", "run", "fusion-mcp"],
      "enabled": true
    }
  }
}
```

Then use in prompts:

```
Use fusion analyze_requirements to analyze: "用户想要添加登录功能"
Use fusion explain_code on @src/auth.py
Use fusion audit_security to check @src/api.py
```

---

## Add to Claude Code

```bash
claude mcp add fusion-mcp -- uv --directory /path/to/fusion-mcp run fusion-mcp
```

---

## Add to Claude Desktop

Edit `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "fusion-mcp": {
      "command": "uv",
      "args": ["--directory", "/path/to/fusion-mcp", "run", "fusion-mcp"]
    }
  }
}
```

---

## Examples

### Analyze Requirements

```
Use fusion write_user_story to create: "用户想要一个购物车，可以添加商品并结账"
```

### Explain Code

```
Use fusion explain_code on @src/main.py
```

### Security Audit

```
Use fusion audit_security to check @src/auth.py
```

### Design Review

```
Use fusion review_design to evaluate:
"Our team wants to migrate from monolith to microservices. 
Current: Django monorepo, 50k lines, 5 developers."
```

### Find Edge Cases

```
Use fusion find_edge_cases for a payment processing function
```

---

## Architecture

```
fusion-mcp/
├── skills/           # 14 specialized skills
│   ├── base.py      # Skill framework
│   ├── po.py        # PO domain
│   ├── techlead.py  # TechLead domain
│   ├── developer.py # Developer domain
│   └── qa.py        # QA domain
│
├── arsenal/         # Practical tools
│   ├── git_ops.py
│   └── project_analyzer.py
│
├── config.py        # Settings
├── sampling.py      # LLM fallback
└── server.py        # FastMCP server
```

---

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `LOG_LEVEL` | `INFO` | Logging verbosity |

---

## License

MIT
