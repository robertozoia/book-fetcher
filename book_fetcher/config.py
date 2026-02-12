import json
import os
from pathlib import Path


def _default_config_path() -> Path:
    config_dir = os.environ.get("XDG_CONFIG_HOME")
    if config_dir:
        return Path(config_dir) / "book-fetcher.json"
    return Path.home() / ".config" / "book-fetcher.json"


def load_config(path: Path | None = None) -> dict:
    """Load configuration from JSON file, with env var overrides.

    Config file format:
    {
        "google_books_api_key": "...",
        "llm": {
            "model": "anthropic/claude-sonnet-4-5-20250929",
            "api_key": "sk-ant-..."
        }
    }

    Environment variable overrides:
    - GOOGLE_BOOKS_API_KEY
    - LLM_MODEL
    - LLM_API_KEY
    """
    config_path = path or _default_config_path()
    config: dict = {}

    if config_path.exists():
        with open(config_path) as f:
            config = json.load(f)

    # Env var overrides
    if env_key := os.environ.get("GOOGLE_BOOKS_API_KEY"):
        config["google_books_api_key"] = env_key

    if env_model := os.environ.get("LLM_MODEL"):
        config.setdefault("llm", {})["model"] = env_model

    if env_api_key := os.environ.get("LLM_API_KEY"):
        config.setdefault("llm", {})["api_key"] = env_api_key

    return config
