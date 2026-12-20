from .registry import REGISTRY
from .conversions import _prepare
from .float_helpers import _two_prod
from .constants import LN2_HI, LN2_LO, _SQRT2, _TWO64, _TWO_M64


def _ln(x):
    """Natural logarithm of a finite x > 0.
    
    Write x = m * 2**e with m in [1/sqrt(2), sqrt(2)). Then 
    ln x = e*ln 2 + ln m, and ln m = 2*atanh(f) with f = (m-1)/(m+1), |f| < 0.172, 
    which converges very quickly. f is corrected for the rounding of m + 1.
    """
    e = 0
    while x >= _TWO64:
        x *= _TWO_M64
        e += 64
    while x < _TWO_M64:
        x *= _TWO64
        e -= 64
    while x >= 2.0:
        x *= 0.5
        e += 1
    while x < 1.0:
        x *= 2.0
        e -= 1
    if x  > _SQRT2:
        x *= 0.5
        e += 1
    n = x - 1.0
    s = x + 1.0
    bb = s - x
    s_err = (1.0 - bb) + (x - (s - bb))
    f = n / s
    p, p_err = _two_prod(f, s)
    f += (((n - p) - p_err) - f * s_err) / s
    f2 = f * f
    p = 1.0 / 25.0
    for j in range(11, 0, -1):
        p = p * f2 + 1.0 / (2 * j + 1)
    return (e * LN2_HI) + (e * LN2_LO + (2.0 * f + 2.0 * f * f2 * p))

def _exact_power(b, n):
    """b**n (integer n >= 0) if every multiplication is exact, otherwise None."""
    r = 1.0
    for _ in range(n):
        r, err = _two_prod(r, b)
        if err != 0.0 or r - r != 0.0: # rounded, overflowed or NaN
            return None
    return r

def _snap(base, x, q):
    """If x is exactly base**n for a whole number n, return n; otherwise q."""
    n = round(q)
    if n == 0 or abs(q - n) > 1e-9 or abs(n) > 1100:
        return q
    p = _exact_power(base, abs(n))
    if p is None:
        return q
    if n > 0:
        return float(n) if x == p else q
    return float(n) if _two_prod(x, p) == (1.0, 0.0) else q

def _positive(v, name):
    v = _prepare(v)
    if v <= 0.0:
        raise ValueError(name + " must be positive")
    return v

@REGISTRY.register("log", "Logarithm: log(x) is natural, log(base, x) uses the given base", (1, 2))
def log(*operands):
    """log(x) is the natural logarithm. log(base, x) is the logarithm of x to that base."""
    if len(operands) == 1:
        return _ln(_positive(operands[0], "x")) + 0.0
    base = _positive(operands[0], "base")
    x = _positive(operands[1], "x")
    if base == 1.0:
        raise ValueError("base cannot be 1")
    return _snap(base, x, _ln(x) / _ln(base)) + 0.0
