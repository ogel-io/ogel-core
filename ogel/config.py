"""YAML config loader with file-based extends support."""

from __future__ import annotations

from pathlib import Path

import yaml

from ogel.errors import ConfigError, ConfigExtendsError, ConfigNotFoundError
from ogel.models import OgelConfig


class ConfigLoader:
    """Loads and merges YAML configs with extends support."""

    def __init__(self, config_dir: Path | None = None):
        self.config_dir = config_dir
        self._cache: dict[str, OgelConfig] = {}

    def load(self, config_path: str | Path) -> OgelConfig:
        """Load config from file with extends resolution."""
        config_path = Path(config_path)

        if not config_path.is_absolute():
            search_dirs = []
            if self.config_dir:
                search_dirs.append(self.config_dir)
            search_dirs.append(Path.cwd() / "configs")
            search_dirs.append(Path.cwd())

            found = None
            for d in search_dirs:
                candidate = d / config_path
                if candidate.exists():
                    found = candidate
                    break

            if found is None:
                msg = f"Config file not found: {config_path}"
                raise ConfigNotFoundError(msg)
            config_path = found

        config_key = str(config_path.resolve())
        if config_key in self._cache:
            return self._cache[config_key]

        config_dir = config_path.parent
        if self.config_dir:
            config_dir = self.config_dir

        with open(config_path) as f:
            raw = yaml.safe_load(f) or {}

        config = self._resolve_extends(raw, config_dir)
        config = OgelConfig(**config)
        self._cache[config_key] = config
        return config

    def _resolve_extends(
        self, raw: dict, config_dir: Path
    ) -> dict:
        """Resolve extends recursively."""
        if "extends" not in raw:
            return raw

        extends_path = raw.pop("extends")
        extends_path = Path(extends_path)
        if not extends_path.is_absolute():
            search_dirs = [config_dir, Path.cwd() / "configs", Path.cwd()]
            found = None
            for d in search_dirs:
                candidate = d / extends_path
                if candidate.exists():
                    found = candidate
                    break
            if found is None:
                msg = f"Extended config not found: {extends_path}"
                raise ConfigExtendsError(msg)
            extends_path = found

        with open(extends_path) as f:
            base_raw = yaml.safe_load(f) or {}

        base_raw = self._resolve_extends(base_raw, extends_path.parent)
        self._merge_configs(base_raw, raw)
        return base_raw

    def _merge_configs(self, base: dict, override: dict) -> None:
        """Merge override config into base config."""
        for key, value in override.items():
            if key in base and isinstance(base[key], list) and isinstance(value, list):
                base[key] = base[key] + value
            elif key in base and isinstance(base[key], dict) and isinstance(value, dict):
                base[key].update(value)
            else:
                base[key] = value


_default_loader: ConfigLoader | None = None


def get_default_loader() -> ConfigLoader:
    """Get default config loader."""
    global _default_loader
    if _default_loader is None:
        _default_loader = ConfigLoader()
    return _default_loader


def set_config_dir(config_dir: Path) -> None:
    """Set default config directory."""
    global _default_loader
    _default_loader = ConfigLoader(config_dir)


def load_config(config_path: str | Path) -> OgelConfig:
    """Load config using default loader."""
    return get_default_loader().load(config_path)