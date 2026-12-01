"""Base configuration for devs ecosystem."""

import os
from pathlib import Path
from typing import Dict, Optional
from abc import ABC, abstractmethod


class BaseConfig(ABC):
    """Base configuration class for devs ecosystem packages."""
    
    # Default directories shared across CLI and webhook
    CLAUDE_CONFIG_DIR = Path.home() / ".devs" / "claudeconfig"
    CODEX_CONFIG_DIR = Path.home() / ".devs" / "codexconfig"
    HERMES_CONFIG_DIR = Path.home() / ".devs" / "hermesconfig"
    ANTIGRAVITY_CONFIG_DIR = Path.home() / ".devs" / "antigravityconfig"

    def __init__(self) -> None:
        """Initialize base configuration."""
        self._workspaces_dir: Optional[Path] = None
        self._bridge_dir: Optional[Path] = None
        self._project_prefix: Optional[str] = None

        claude_config_env = os.getenv("DEVS_CLAUDE_CONFIG_DIR")
        self.claude_config_dir = Path(claude_config_env) if claude_config_env else self.CLAUDE_CONFIG_DIR

        codex_config_env = os.getenv("DEVS_CODEX_CONFIG_DIR")
        self.codex_config_dir = Path(codex_config_env) if codex_config_env else self.CODEX_CONFIG_DIR

        hermes_config_env = os.getenv("DEVS_HERMES_CONFIG_DIR")
        hermes_config_dir = Path(hermes_config_env) if hermes_config_env else self.HERMES_CONFIG_DIR
        # Bypass __setattr__: pydantic subclasses reject attributes they don't declare as
        # fields, and devs-webhook releases from before Hermes support don't declare this
        # one. Their `devs-common>=` pin lets a newer devs-common be installed alongside.
        object.__setattr__(self, "hermes_config_dir", hermes_config_dir)

        antigravity_config_env = os.getenv("DEVS_ANTIGRAVITY_CONFIG_DIR")
        antigravity_config_dir = (
            Path(antigravity_config_env) if antigravity_config_env else self.ANTIGRAVITY_CONFIG_DIR
        )
        # Same bypass as above, for devs-webhook releases without this field
        object.__setattr__(self, "antigravity_config_dir", antigravity_config_dir)

    @property
    def workspaces_dir(self) -> Path:
        """Get workspaces directory."""
        if self._workspaces_dir is None:
            # Default can be overridden by subclasses
            workspaces_env = os.getenv("DEVS_WORKSPACES_DIR")
            if workspaces_env:
                self._workspaces_dir = Path(workspaces_env)
            else:
                self._workspaces_dir = self.get_default_workspaces_dir()
        return self._workspaces_dir
    
    @workspaces_dir.setter
    def workspaces_dir(self, value: Path) -> None:
        """Set workspaces directory."""
        self._workspaces_dir = value
    
    @property
    def bridge_dir(self) -> Path:
        """Get bridge directory."""
        if self._bridge_dir is None:
            # Default can be overridden by subclasses
            bridge_env = os.getenv("DEVS_BRIDGE_DIR")
            if bridge_env:
                self._bridge_dir = Path(bridge_env)
            else:
                self._bridge_dir = self.get_default_bridge_dir()
        return self._bridge_dir
    
    @bridge_dir.setter
    def bridge_dir(self, value: Path) -> None:
        """Set bridge directory."""
        self._bridge_dir = value
    
    @property
    def project_prefix(self) -> str:
        """Get project prefix."""
        if self._project_prefix is None:
            self._project_prefix = os.getenv("DEVS_PROJECT_PREFIX", self.get_default_project_prefix())
        return self._project_prefix
    
    @project_prefix.setter
    def project_prefix(self, value: str) -> None:
        """Set project prefix."""
        self._project_prefix = value
    
    @abstractmethod
    def get_default_workspaces_dir(self) -> Path:
        """Get default workspaces directory. Override in subclasses."""
        pass
    
    @abstractmethod
    def get_default_bridge_dir(self) -> Path:
        """Get default bridge directory. Override in subclasses."""
        pass
    
    @abstractmethod
    def get_default_project_prefix(self) -> str:
        """Get default project prefix. Override in subclasses."""
        pass
    
    @property
    def container_labels(self) -> Dict[str, str]:
        """Standard labels applied to containers."""
        return {
            "devs.managed": "true",
            "devs.version": "0.1.0",
        }
    
    def ensure_directories(self) -> None:
        """Ensure required directories exist."""
        self.workspaces_dir.mkdir(parents=True, exist_ok=True)
        self.bridge_dir.mkdir(parents=True, exist_ok=True)
        self.claude_config_dir.mkdir(parents=True, exist_ok=True)
        self.codex_config_dir.mkdir(parents=True, exist_ok=True)
        # Bind-mounted into containers, so these must exist before `devcontainer up`
        self.hermes_config_dir.mkdir(parents=True, exist_ok=True)
        self.antigravity_config_dir.mkdir(parents=True, exist_ok=True)
