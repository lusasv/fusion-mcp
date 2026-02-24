"""
Skills Base - Framework para skills especializadas por domínio.
"""

from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Callable, Optional

from fastmcp import Context, FastMCP

logger = logging.getLogger(__name__)


@dataclass
class SkillResult:
    """Resultado estruturado de uma skill."""

    success: bool
    summary: str
    details: dict[str, Any] = None
    artifacts: dict[str, Any] = None

    def __post_init__(self):
        self.details = self.details or {}
        self.artifacts = self.artifacts or {}


class Skill(ABC):
    """Classe base para todas as skills."""

    name: str = ""
    description: str = ""
    domain: str = ""  # po, techlead, developer, qa

    def __init__(self, context: Any = None) -> None:
        self.context = context

    @abstractmethod
    def register_tools(self, mcp: FastMCP) -> None:
        """Registra as tools da skill."""
        pass

    def get_system_prompt(self) -> str:
        return f"""You are a {self.name} expert ({self.domain} domain).
{self.description}

Provide thorough, actionable insights."""


class SkillRegistry:
    """Registro de skills por domínio."""

    _instance: "SkillRegistry | None" = None
    _skills: dict[str, type[Skill]] = {}
    _by_domain: dict[str, list[str]] = {}

    @classmethod
    def get_instance(cls) -> "SkillRegistry":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @classmethod
    def register(cls, skill_class: type[Skill]) -> type[Skill]:
        cls._skills[skill_class.name] = skill_class
        domain = skill_class.domain
        if domain not in cls._by_domain:
            cls._by_domain[domain] = []
        cls._by_domain[domain].append(skill_class.name)
        return skill_class

    @classmethod
    def get(cls, name: str) -> type[Skill] | None:
        return cls._skills.get(name)

    @classmethod
    def by_domain(cls, domain: str) -> list[str]:
        return cls._by_domain.get(domain, [])

    @classmethod
    def all(cls) -> dict[str, list[str]]:
        return dict(cls._by_domain)


def skill(name: str, domain: str, description: str = "") -> Callable[[type[T]], type[T]]:
    """Decorador para registrar uma skill."""

    def decorator(cls: type[T]) -> type[T]:
        cls.name = name
        cls.domain = domain
        cls.description = description
        SkillRegistry.register(cls)
        return cls

    return decorator
