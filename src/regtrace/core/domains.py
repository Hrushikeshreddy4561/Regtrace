import re
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator


class DomainConfigError(ValueError):
    """Raised when a domain directory has invalid or unreadable configuration."""


class DomainPaths(BaseModel):
    model_config = ConfigDict(extra="forbid")

    manifest: Path
    graph: Path
    policy: Path
    ground_truth: Path

    @field_validator("manifest", "graph", "policy", "ground_truth", mode="before")
    @classmethod
    def require_safe_relative_paths(cls, value: str | Path) -> Path:
        path = Path(value)
        if path.is_absolute() or ".." in path.parts:
            raise ValueError("domain data paths must stay inside the domain directory")
        if not path.parts:
            raise ValueError("domain data paths cannot be empty")
        return path


class DomainConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(min_length=1)
    display_name: str = Field(min_length=1)
    description: str = Field(min_length=1)
    paths: DomainPaths
    domain_dir: Path = Field(exclude=True, repr=False)

    @property
    def manifest_path(self) -> Path:
        return self.domain_dir / self.paths.manifest

    @property
    def graph_path(self) -> Path:
        return self.domain_dir / self.paths.graph

    @property
    def policy_path(self) -> Path:
        return self.domain_dir / self.paths.policy

    @property
    def ground_truth_path(self) -> Path:
        return self.domain_dir / self.paths.ground_truth


class DomainLoader:
    """Discover and load domain definitions without domain-specific code."""

    def __init__(self, domains_dir: Path | None = None) -> None:
        project_root = Path(__file__).resolve().parents[3]
        self.domains_dir = (domains_dir or project_root / "domains").resolve()

    def load(self, name: str) -> DomainConfig:
        if not re.fullmatch(r"[a-z][a-z0-9_]*", name):
            raise DomainConfigError(
                "domain name must start with a lowercase letter and contain "
                "only lowercase letters, digits, or underscores"
            )

        domain_dir = self.domains_dir / name
        config_path = domain_dir / "config.yaml"
        if not config_path.is_file():
            raise FileNotFoundError(f"Domain config not found: {config_path}")

        try:
            config_data = yaml.safe_load(config_path.read_text(encoding="utf-8"))
        except yaml.YAMLError as exc:
            raise DomainConfigError(f"Invalid YAML in {config_path}: {exc}") from exc

        if not isinstance(config_data, dict):
            raise DomainConfigError(
                f"Domain config must contain a YAML mapping: {config_path}"
            )

        try:
            config = DomainConfig.model_validate(
                {**config_data, "domain_dir": domain_dir.resolve()}
            )
        except ValidationError as exc:
            raise DomainConfigError(f"Invalid domain config {config_path}: {exc}") from exc

        if config.name != name:
            raise DomainConfigError(
                f"Domain config name {config.name!r} does not match directory {name!r}"
            )
        return config

    def load_all(self) -> list[DomainConfig]:
        if not self.domains_dir.is_dir():
            raise FileNotFoundError(f"Domains directory not found: {self.domains_dir}")

        return [
            self.load(directory.name)
            for directory in sorted(self.domains_dir.iterdir())
            if directory.is_dir() and (directory / "config.yaml").is_file()
        ]
