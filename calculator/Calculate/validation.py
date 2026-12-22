from .constants import *

def ensure_range(lower, upper, min_inclusive, max_inclusive, operands : list) -> list:
    """Return all operands if they fall into the required range.
    Else raise ValueError."""
    
    for operand in operands:
        if operand < lower or (operand == lower and not min_inclusive):
            raise ValueError(
                f"All operands must be {'greater than or equal to' if min_inclusive else 'greater than'} {lower}."
            )
        
        if operand > upper or (operand == upper and not max_inclusive):
            raise ValueError(
                f"All operands must be {'less than or equal to' if max_inclusive else 'less than'} {upper}."
            )
    
    return operands

def ensure_integer(x, name="x", allow_inf=True):
    """Return x if it is an integer, else raise.
    
    TypeError : not an integer (bool rejected).
    ValueError : infinity when allow_inf is False.
    """
    if isinstance(x, bool):
        raise TypeError(f"{name} must be an integer")

    if isinstance(x, float) and abs(x) == INF:
        if allow_inf:
            return x
        raise ValueError(f"{name} must be a finite integer")

    if not isinstance(x, int):
        raise ValueError(f"{name} must be an integer")
    return x      

def ensure_not_all(val, operands : list):
    """Return operands if not all equal to val.
    Else raise ValueError."""
    for operand in operands:
        if operand != val:
            return operands
    raise ValueError(f"Not all operands can equal {val}.")

def ensure_domain(value, limit):
    """Ensure |value| <= limit."""
    check_real(value, "x")
    check_real(limit, "limit")

    if limit < 0:
        raise ValueError(f"Domain limit must be non-negative")
    
    if abs(value) > limit:
        raise ValueError(
            f"Domain error: |x| must be <= {limit} (currently {value})."
        )
    
    return value

def check_real(x, name="x", allow_inf=False):
    """Return x unchanged if it is a valid real number, else raise.
       
    TypeError  : not an int or float (bool rejected on purpose).
    ValueError : NaN, or an infinity when allow_inf is False.
    """
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        raise TypeError(f"{name} must be a real number, got {type(x).__name__}")
    if isinstance(x, float):
        if x != x:
            raise ValueError(f"{name} must not be NaN")
        if not allow_inf and abs(x) == INF:
            raise ValueError(f"{name} must be finite")
    return x

def validate_nth_root(s, n):
    """Validate operands for real nth-root operation."""

    s = check_real(s, "s")
    n = check_real(n, "n")

    if n == 0:
        raise ValueError("n must be non-zero")

    if s < 0 and (not isinstance(n, int) or n % 2 == 0):
        raise ValueError("negative s requires an odd integer n")

    if s == 0 and n < 0:
        raise ValueError("0 has no root with negative n")

    return s, n

def validate_power(x, y):
    x = check_real(x, "x", allow_inf=True)
    y = check_real(y, "y", allow_inf=True)
    
    ensure_not_all(0, [x, y])

    if x == INF and y == 0:
        raise ValueError("x, y cannot be INF, 0")
    elif x == 0 and y < 0:
        raise ValueError("x cannot equal 0 if y<0")
    elif x < 0 and not isinstance(y, int):
        raise ValueError("x cannot be negative if y is not an integer")
    
    return x, y

def validate_multiply(x, y):
    """Return x, y if valid (real and not 0 and INF).
    Else raise ValueError"""
    x = check_real(x, "x", allow_inf=True)
    y = check_real(y, "y", allow_inf=True)
    if (x == 0 and y == INF) or (x == INF and y == 0):
        raise ValueError("x, y cannot be 0, INF in either order")
    else:
        return x, y

def validate_divide(x, y):
    """Return x, y if valid (real; y != 0; x, y not both infinite). Else raise ValueError."""
    x = check_real(x, "x", allow_inf=True)
    y = check_real(y, "y", allow_inf=True)
    y = ensure_not_all(0, [y])[0]
    x, y = ensure_not_all(INF, [x, y])
    return x, y