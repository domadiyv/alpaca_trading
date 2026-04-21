from .base import Strategy
from .examples.sma_crossover import SmaCrossover

_REGISTRY: dict[str, type[Strategy]] = {
    "sma_crossover": SmaCrossover,
}


def get_strategy(name: str) -> type[Strategy]:
    if name not in _REGISTRY:
        raise KeyError(f"Unknown strategy '{name}'. Known: {list(_REGISTRY)}")
    return _REGISTRY[name]


def register(name: str, cls: type[Strategy]) -> None:
    _REGISTRY[name] = cls
