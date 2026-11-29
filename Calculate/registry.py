from collections.abc import Callable
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from Calculate.complex import Complex

type Operation = Callable[..., float | int | Complex]
OPERATIONS: dict[str, Operation] = {}


def register(name: str):
    def decorator[**TP](func: Callable[TP, float | int | Complex]):
        OPERATIONS[name] = func
        return func

    return decorator


def execute(name: str, *operands: Any):
    try:
        operation = OPERATIONS[name]

    except KeyError:
        raise ValueError(f"Unknown operation '{operation}'")

    return operation(*operands)
