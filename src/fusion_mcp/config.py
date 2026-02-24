"""Configuration management for Fusion MCP Server."""

from __future__ import annotations

from typing import Any

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class ProviderConfig(BaseSettings):
    """Configuração para um provider específico."""

    model_config = SettingsConfigDict(extra="ignore")

    enabled: bool = Field(default=True, description="Enable or disable this provider")
    priority: int = Field(default=100, description="Load priority (lower = first)")


class GitHubConfig(ProviderConfig):
    """Configuração do provider GitHub."""

    pass


class GitCLIConfig(ProviderConfig):
    """Configuração do provider Git CLI."""

    pass


class GitLabConfig(ProviderConfig):
    """Configuração do provider GitLab (future)."""

    url: str = Field(default="", description="GitLab instance URL")
    token: str = Field(default="", description="GitLab API token")


class JiraConfig(ProviderConfig):
    """Configuração do provider Jira (future)."""

    url: str = Field(default="", description="Jira instance URL")
    user: str = Field(default="", description="Jira user email")
    token: str = Field(default="", description="Jira API token")
    project_key: str = Field(default="", description="Default project key")


class Settings(BaseSettings):
    """Configurações principais do servidor Fusion MCP."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Server identity
    server_name: str = Field(default="fusion-mcp")
    server_version: str = Field(default="0.2.0")
    log_level: str = Field(default="INFO")

    # Plugin/Skill configuration
    enabled_skills: list[str] = Field(
        default=["po", "techlead", "developer", "qa"],
        description="List of enabled skills",
    )
    enabled_providers: list[str] = Field(
        default=["github", "git"],
        description="List of enabled providers",
    )

    # GitHub — optional, auto-detected from gh CLI / git remote if not set
    github_repo: str = Field(
        default="",
        description="Repository in 'owner/repo' format. Auto-detected from gh CLI if omitted.",
    )
    github_default_branch: str = Field(default="main")
    github_labels_story: list[str] = Field(
        default=["user-story", "feature"],
        description="Labels applied to User Story issues",
    )

    # Project context — helps agents understand your codebase
    project_name: str = Field(default="")
    project_description: str = Field(default="")
    project_tech_stack: str = Field(
        default="",
        description="Current stack, e.g. 'Python 3.12, FastAPI, PostgreSQL'",
    )

    # Pipeline behaviour
    pipeline_require_approval: bool = Field(
        default=True,
        description="Require human approval (ctx.elicit) between pipeline stages",
    )
    pipeline_max_tokens: int = Field(default=4096)

    # Playwright
    playwright_browser: str = Field(default="chromium")
    playwright_base_url: str = Field(default="http://localhost:3000")

    # Bedrock fallback — used when the MCP client doesn't support sampling with tools
    # (e.g. GitHub Copilot). Leave bedrock_region empty to disable the fallback.
    # Credentials are read automatically from AWS env vars / ~/.aws/credentials.
    bedrock_region: str = Field(
        default="",
        description="AWS region for Bedrock fallback, e.g. 'us-east-1'. Empty = disabled.",
    )
    bedrock_model: str = Field(
        default="us.anthropic.claude-sonnet-4-5-20251001-v1:0",
        description="Bedrock cross-region inference model ID.",
    )

    # NOTE: No GITHUB_TOKEN — authentication is handled by the gh CLI.
    # Run `gh auth login` once in your terminal; this server picks it up automatically.
    #
    # NOTE: No ANTHROPIC_API_KEY — primary sampling uses the MCP client's LLM (e.g. Claude Code).
    # Set BEDROCK_REGION for clients that don't support tool-augmented sampling (e.g. Copilot).


settings = Settings()
