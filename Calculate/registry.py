from collections.abc import Callable
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from Calculate.complex import Complex

type Operation = Callable[..., float | int | Complex]
OPERATIONS: dict[str, Operation] = {}


def register(name):
    def decorator(func):
        OPERATIONS[name] = func
        return func
    return decorator

def execute(name, *operands):
    try:
        operation = OPERATIONS[name]

    except KeyError:
        raise ValueError(
            f"Unknown operation '{operation}'"
        )

    return operation(*operands)