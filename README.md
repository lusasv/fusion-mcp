# Fusion MCP

AI-powered software development pipeline — from User Story to Pull Request.

Built with [fastmcp](https://gofastmcp.com) and `uv`. Uses the MCP client's LLM via `ctx.sample()` — **no Anthropic API key required**.

---

## Pipeline

```
PO Agent          → creates User Story (sampling)
Tech Lead Agent   → designs Architecture (sampling)
Developer Agent   → generates Code (sampling + tool use)
Code Reviewer     → reviews the implementation (sampling)
QA Agent          → generates Playwright tests (sampling + background task)
GitHub            → creates branch, PR, issues (gh CLI)
```

Human-in-the-loop checkpoints (`ctx.elicit()`) between each stage — opt out with `PIPELINE_REQUIRE_APPROVAL=false`.

---

## Prerequisites

```bash
# 1. uv (if not installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. GitHub CLI (if not installed)
brew install gh        # macOS
# or: https://cli.github.com

# 3. Authenticate GitHub once
gh auth login

# 4. Install Playwright browsers (optional — only needed for QA runs)
uv run playwright install chromium
```

---

## Quick Start

```bash
# Clone / open the project
cd /path/to/fusion-mcp

# Copy and edit environment config
cp .env.example .env
# Edit .env: set PROJECT_NAME, PROJECT_TECH_STACK, etc.

# Run the server (stdio mode — used by MCP clients)
uv run fusion-mcp

# Or run in HTTP mode (for testing in browser)
uv run fusion-mcp --transport http --port 8000
```

The server auto-detects your GitHub repo from the current git context.
Override only if needed: `GITHUB_REPO=your-org/your-repo` in `.env`.

---

## Add to GitHub Copilot (VS Code)

In the **empty project directory** you open with Copilot, create `.vscode/mcp.json`:

```json
{
  "servers": {
    "fusion-mcp": {
      "type": "stdio",
      "command": "uv",
      "args": [
        "--directory",
        "/Users/user/Projects/BRQ/MCP/fusion-mcp",
        "run",
        "fusion-mcp"
      ]
    }
  }
}
```

Then in VS Code:
1. Open the Command Palette (`Cmd+Shift+P`)
2. Run **"MCP: List Servers"** — confirm `fusion-mcp` appears
3. Click the Copilot chat icon → **Agent mode** (`@` menu)
4. The `fusion-mcp` tools are now available

> **Tip:** You can also add this to your VS Code User Settings (`settings.json`) under the `"mcp"` key to make it available in every workspace.

---

## Add to Claude Code

```bash
# From inside any project directory
claude mcp add fusion-mcp -- uv --directory /Users/user/Projects/BRQ/MCP/fusion-mcp run fusion-mcp
```

Or edit `~/.claude/claude_code_config.json` manually (same JSON structure as `.vscode/mcp.json` above, using the `"mcpServers"` key).

---

## Add to Claude Desktop

Edit `~/Library/Application Support/Claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "fusion-mcp": {
      "command": "uv",
      "args": [
        "--directory",
        "/Users/user/Projects/BRQ/MCP/fusion-mcp",
        "run",
        "fusion-mcp"
      ]
    }
  }
}
```

Restart Claude Desktop.

---

## Environment Variables (`.env`)

| Variable | Default | Description |
|---|---|---|
| `PROJECT_NAME` | `""` | Shown to agents for context |
| `PROJECT_DESCRIPTION` | `""` | Short project description |
| `PROJECT_TECH_STACK` | `""` | e.g. `Python 3.12, FastAPI, PostgreSQL` |
| `GITHUB_REPO` | auto-detected | `owner/repo` — only needed outside a git repo |
| `GITHUB_DEFAULT_BRANCH` | `main` | Target branch for PRs |
| `PIPELINE_REQUIRE_APPROVAL` | `true` | Set `false` to skip human-approval prompts |
| `PLAYWRIGHT_BASE_URL` | `http://localhost:3000` | Base URL for QA tests |
| `LOG_LEVEL` | `INFO` | Logging verbosity |

No `GITHUB_TOKEN` — auth is handled by `gh auth login`.
No `ANTHROPIC_API_KEY` — sampling delegates to the MCP client's LLM.

---

## Tools Reference

### PO Agent
| Tool | Description |
|---|---|
| `po_create_user_story` | Generate a User Story from a feature description |
| `po_refine_user_story` | Refine an existing story with feedback |
| `po_generate_acceptance_criteria` | Generate BDD acceptance criteria |
| `po_list_stories` | List all stories in memory |
| `po_get_story` | Get a specific story by ID |

### Tech Lead Agent
| Tool | Description |
|---|---|
| `techlead_design_architecture` | Design architecture for a user story |
| `techlead_create_adr` | Create an Architecture Decision Record |
| `techlead_estimate_complexity` | Estimate story complexity and effort |
| `techlead_review_architecture` | Review an existing architecture plan |

### Developer Agent
| Tool | Description |
|---|---|
| `dev_implement_feature` | Generate implementation files for a story |
| `dev_get_file` | Get a specific generated file |
| `dev_code_review` | Request a code review |
| `dev_fix_implementation` | Apply fixes from a review |

### QA Agent
| Tool | Description |
|---|---|
| `qa_generate_test_suite` | Generate Playwright test suite |
| `qa_generate_playwright_tests` | Generate `.spec.ts` test files |
| `qa_run_playwright_tests` | Run tests (background task with progress) |
| `qa_get_test_file` | Get a specific test file |

### GitHub Tools
| Tool | Description |
|---|---|
| `github_status` | Check gh CLI auth and repo status |
| `github_create_issue` | Create a GitHub issue |
| `github_create_branch` | Create a new branch |
| `github_create_pr` | Create a pull request |
| `github_list_issues` | List open issues |
| `github_add_comment` | Add a comment to an issue or PR |
| `github_get_file` | Get file content from the repo |
| `github_list_branches` | List branches |
| `github_trigger_workflow` | Trigger a GitHub Actions workflow |
| `github_repo_info` | Get repo metadata |

### Pipeline
| Tool | Description |
|---|---|
| `pipeline_run_full` | Run the full pipeline (Story → PR) |
| `pipeline_get_status` | Get pipeline status |
| `pipeline_list` | List all pipeline runs |
| `pipeline_summary_report` | Generate a Markdown summary report |

---

## Prompts

Invoke these from any MCP client to get pre-filled prompts:

- `create_user_story` — Start a new user story
- `design_architecture` — Design architecture for a story
- `implement_feature` — Implement a feature
- `run_full_pipeline` — Kick off the full pipeline
- `code_review_checklist` — Get a code review checklist

---

## Resources

Access pipeline artifacts as MCP resources:

```
fusion://info                          # Server info and capabilities
fusion://stories                       # All user stories
fusion://pipelines                     # All pipeline runs
fusion://config                        # Current configuration
fusion://stories/{story_id}            # Specific story
fusion://architecture/{story_id}       # Architecture plan
fusion://implementation/{story_id}     # Generated code
fusion://review/{story_id}             # Code review results
fusion://tests/{story_id}              # Test suite
fusion://pipeline/{pipeline_id}        # Pipeline run details
```
