from .validation import *
from .registry import REGISTRY

@REGISTRY.register("add", "Addition", 2)
def add(x, y):
    """Return sum of x and y. x, y must be real."""
    x = check_real(x, "x", allow_inf=True)
    y = check_real(y, "y", allow_inf=True)

    return x + y

@REGISTRY.register("subtract", "Subtraction", 2)
def subtract(x, y):
    """Return difference between x and y. x, y must be real but not both infinite."""
    x = check_real(x, "x", allow_inf=True)
    y = check_real(y, "y", allow_inf=True)
    x, y = ensure_not_all(INF, [x, y])

    return x - y

@REGISTRY.register("multiply", "Multiplication", 2)
def multiply(x, y):
    """Return product of x and y. x, y must satisfy various criteria (see validate_multiply)."""
    x, y = validate_multiply(x, y)

    return x * y

@REGISTRY.register("divide", "Division", 2)
def divide(x, y):
    """Return quotient of x and y. x, y must satisfy various criteria (see validate_divide)."""
    x, y = validate_divide(x, y)

    return x / y

@REGISTRY.register("int_divide", "Integer division", 2)
def int_divide(x, y):
    """Return floor of quotient of x and y. x, y must satisfy various criteria (see validate_divide)."""
    x, y = validate_divide(x, y)

    return int(x / y)

@REGISTRY.register("power", "Exponentiation", 2)
def power(x, y):
    """Return y-th power of x. x, y must satisfy various criteria (see validate_power)."""
    x, y = validate_power(x, y)

    return x ** y
    
@REGISTRY.register("modulus", "Remainder", 2)
def modulus(x, y):
    """Return remainder of x / y. x, y must satisfy various criteria (see validate_divide)."""
    x, y = validate_divide(x, y)
    return ((x / y) - (x // y)) * y