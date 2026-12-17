"""Runtime configuration from environment variables (and an optional .env file)."""

import os
from dataclasses import dataclass
from pathlib import Path

DEFAULT_MODEL = "gpt-5.4-mini"
DEFAULT_TIMEOUT_S = 90.0

# Single source of truth for supported variables; used by load_config() and `risky --help`.
ENV_VARS: list[tuple[str, str]] = [
    ("OPENAI_API_KEY", "OpenAI API key (required)"),
    ("RISKY_MODEL", f"model used by all agents (default: {DEFAULT_MODEL})"),
    ("RISKY_TIMEOUT", f"per-request timeout in seconds (default: {DEFAULT_TIMEOUT_S:g})"),
]


class ConfigError(RuntimeError):
    pass


@dataclass(frozen=True)
class Config:
    api_key: str
    model: str
    timeout_s: float


def load_dotenv(path: Path = Path(".env")) -> None:
    """Minimal .env loader: KEY=VALUE lines; never overrides variables already set."""
    if not path.is_file():
        return
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip("'\""))


def load_config() -> Config:
    load_dotenv()
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        raise ConfigError("no API key: set OPENAI_API_KEY in the environment or .env")
    return Config(
        api_key=api_key,
        model=os.environ.get("RISKY_MODEL", DEFAULT_MODEL),
        timeout_s=float(os.environ.get("RISKY_TIMEOUT", DEFAULT_TIMEOUT_S)),
    )
