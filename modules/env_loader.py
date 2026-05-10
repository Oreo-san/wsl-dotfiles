"""Load key=value pairs from a .env file."""

from pathlib import Path
from typing import Dict


def load_env(env_path: Path, log=None) -> Dict[str, str]:
    """
    Read a .env file and return a dict of key=value pairs.
    Lines starting with # are ignored. Quoted values are unquoted.
    Does NOT set os.environ — values are only returned as a dict.
    """
    env: Dict[str, str] = {}

    if not env_path.exists():
        msg = (
            f".env file not found at: {env_path}\n"
            "  Copy .env.example → .env and fill in your API keys before running."
        )
        if log:
            log.warn(msg)
        else:
            print(f"WARNING: {msg}")
        return env

    with open(env_path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            key   = key.strip()
            value = value.strip().strip('"').strip("'")
            if key:
                env[key] = value

    if log:
        # Log count but never log the values themselves
        log.success(f"Loaded .env  ({len(env)} variable(s))")

    return env
