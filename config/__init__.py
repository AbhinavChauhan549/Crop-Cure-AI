"""
Configuration loader for Crop Doctor.
"""

import yaml
import os
from pathlib import Path
from typing import Dict, Any, Optional


_config_cache: Optional[Dict[str, Any]] = None


def load_config(config_path: str = None) -> Dict[str, Any]:
    """Load configuration from YAML file."""
    global _config_cache

    if _config_cache is not None:
        return _config_cache

    if config_path is None:
        config_path = Path(__file__).parent / "settings.yaml"

    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Config file not found: {config_path}")

    with open(config_path, 'r') as f:
        _config_cache = yaml.safe_load(f)

    return _config_cache


def get_config(key: str = None, default: Any = None) -> Any:
    """Get configuration value by key (supports dot notation)."""
    config = load_config()

    if key is None:
        return config

    # Support dot notation (e.g., "model.confidence_threshold")
    keys = key.split('.')
    value = config
    for k in keys:
        if isinstance(value, dict) and k in value:
            value = value[k]
        else:
            return default

    return value


def reset_config():
    """Reset configuration cache."""
    global _config_cache
    _config_cache = None


if __name__ == "__main__":
    config = load_config()
    print(yaml.dump(config, default_flow_style=False))