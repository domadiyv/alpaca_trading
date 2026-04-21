from pathlib import Path

import yaml


def load_universe(path: str | Path) -> list[str]:
    """Load a symbol universe from a YAML file containing a top-level 'symbols' list."""
    p = Path(path)
    with p.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    symbols = data.get("symbols", [])
    if not isinstance(symbols, list):
        raise ValueError(f"{p}: 'symbols' must be a list")
    return [str(s) for s in symbols]
