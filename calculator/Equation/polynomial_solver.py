from ..Calculate.float_helpers import _two_prod, _two_sum, _decompose, _scale2
from ..Calculate.roots import _sqrt
from .errors import *

_TOO_WIDE = "coefficients span too wide a range, or a root exceeds the float range"

def _cubic_dd(a, b, c, d, x):
    s, r = a, 0.0
    p, pe = _two_prod(s, x)
    s, se = _two_sum(p, b)
    r = r * x + (pe + se)
    p, pe = _two_prod(s, x)
    s, se = _two_sum(p, c)
    r = r * x + (pe + se)
    p, pe = _two_prod(s, x)
    s, se = _two_sum(p, d)
    r = r * x + (pe + se)
    return s + r

def _eval(a, b, c, d, x):
    """(v, step): v has the sign of f(x) and step is f(x)/f'(x) (None if f'(x)
    is 0). For huge |x| the cubic is rescaled by an exact power of two; v is
    then f(x) divided by a positive power of two."""
    if -1e18 < x < 1e18:
        v = _cubic_dd(a, b, c, d, x)
        slope = (3.0 * a * x + 2 * b) * x + c
        return v, (v / slope if slope != 0.0 else None)
    e = _decompose(abs(x))[1]
    u = _scale2(x, -e) # |u| is roughly 1
    bb, cc, dd = _scale2(b, -e), _scale2(c, -2 * e), _scale2(d, -3 * e)
    v = _cubic_dd(a, bb, cc, dd, u)           # f(x) / 2**(3*e)
    slope = (3.0 * a * u + 2.0 * bb) * u + cc # f'(x) / 2**(2*e)
    return v, (_scale2(v / slope, e) if slope != 0.0 else None)

def _quad_core(c, b, a):
    """Real roots of a*x**2 + b*x + c, ascending. a != 0 and the three
    coefficients already scaled to about 1 (see _quadratic_roots)."""
    p1, e1 = _two_prod(b, b)
    p2, e2 = _two_prod(4.0 * a, c)
    d = (p1 - p2) + (e1 - e2)
    if d < 0.0:
        return []
    if d == 0.0:
        r = -b / (2.0 * a)
        return [r, r]
    s = _sqrt(d)
    q = -0.5 * (b + s) if b >= 0.0 else -0.5 * (b - s)
    x1, x2 = q / a, c / q
    return [x1, x2] if x1 <= x2 else [x2, x1]

def _quadratic_roots(c, b, a):
    k = _decompose(max(abs(a), abs(b), abs(c)))[1]
    return _quad_core(_scale2(c, -k), _scale2(b, -k), _scale2(a, -k))

def _bracketed_root(a, b, c, d, lo, hi):
    """Root of the cubic between lo and hi, where it changes sign. 
    Newton's method, falling back to bisection wherever Newton leaves the 
    bracket."""
    flo, _ = _eval(a, b, c, d, lo)
    fhi, _ = _eval(a, b, c, d, hi)
    if flo == 0.0:
        return lo
    if fhi == 0.0:
        return hi
    lo_positive = flo > 0.0
    slope_lo = abs((3.0 * a * lo + 2.0 * b) * lo + c)
    slope_hi = abs((3.0 * a * hi + 2.0 * b) * hi + c)
    x = lo if slope_lo >= slope_hi else hi # Start where curve is steepest
    for _ in range(4000):
        mid = 0.5 * lo + 0.5 * hi
        if mid <= lo or mid >= hi: # lo and hi are neighbouring floats
            break
        v, step = _eval(a, b, c, d, x)
        if v == 0.0:
            return x
        if (v > 0.0) == lo_positive:
            lo = x
        else:
            hi = x
        xn = x - step if step is not None else mid
        x = xn if lo < xn < hi else 0.5 * lo + 0.5 * hi
    flo = abs(_eval(a, b, c, d, lo)[0])
    fhi = abs(_eval(a, b, c, d, hi)[0])
    return lo if flo <= fhi else hi

def _cubic_core(d, c, b, a):
    """Real roots of a*x**3 + b*x**2 + c*x + d, ascending, for coefficients that
    are already balanced (see _cubic_roots). a, d != 0."""
    if a < 0.0:
        a, b, c, d = -a, -b, -c, -d
    # Every real root lies in (-R, R). The factor 2 keeps R safely outside the
    # roots even when the +1 is lost to rounding (the sign of f(+-R) must be right).
    R = 2.0 * (1.0 + max(abs(b), abs(c), abs(d)) / a)
    if R == float("inf"):
        raise OverflowError(
            "coefficients span too wide a range, or a root exceeds the float range"
        )

    def between(lo, hi):
        """Root in [lo, hi]; falls back to the whole range if the signs at
        the ends do not differ (only possible through rounding)."""
        flo = _eval(a, b, c, d, lo)[0]
        fhi = _eval(a, b, c, d, hi)[0]
        if (flo > 0.0) == (fhi > 0.0) and flo != 0.0 and fhi != 0.0:
            lo, hi = -R, R
        return _bracketed_root(a, b, c, d, lo, hi)

    # Where the cubic turns: roots of 3a*x**2 + 2b*x + c, from
    # D = b*b - 3*a*c (kept accurate with exact products).
    a3, a3e = _two_prod(3.0, a)
    p1, e1 = _two_prod(b, b)
    p2, e2 = _two_prod(a3, c)
    D = (p1 - p2) + ((e1 - e2) - a3e * c)
    if D < 0.0:
        return [between(-R, R)] # always rising: one real root
    if D == 0.0:
        x0 = -b / a3
        if _eval(a, b, c, d, x0)[0] == 0.0:
            return [x0, x0, x0] # triple root
    s = _sqrt(D)
    q = -(b + s) if b >= 0.0 else s - b
    if q == 0.0: # b == c == 0: a*x**3 + d is monotonic, with one real root
        return [between(-R, R)] # the turning-point formulae would give 0/0
    t1, t2 = q / a3, c / q
    if t1 > t2:
        t1, t2 = t2, t1
    f1 = _eval(a, b, c, d, t1)[0] # local maximum
    f2 = _eval(a, b, c, d, t2)[0] # local minimum
    if f1 > 0.0 and f2 < 0.0: # three separate roots
        return [between(-R, t1), between(t1, t2), between(t2, R)]
    if f1 == 0.0 and f2 < 0.0: # double root at t1
        return [t1, t1, between(t2, R)]
    if f2 == 0.0 and f1 > 0.0: # double root at t2
        return [between(-R, t1), t2, t2]
    if f2 > 0.0:
        return [between(-R, t1)] # one root, lefts of the turns
    if f1 < 0.0:
        return [between(t2, R)] # one root, right of the turns
    return [between(-R, R)]

def _cubic_roots(d, c, b, a):
    """Real roots of a*x**3 + b*x**2 + c*x + d (a != 0), ascending.
    A double root is listed twice and a triple root three times."""
    if d == 0.0: # x * (a*x**2 + b*x + c)
        roots = [r + 0.0 for r in _quadratic_roots(c, b, a)] + [0.0]
        roots.sort()
        return roots
    # Balance: substitute x = 2**m + y so that |a * 2**(3m)| and |d| are about
    # equal, then scale eveyrthing so the largest coefficient is about 1. Roots
    # are y * 2 ** m.
    m = (_decompose(abs(d))[1] - _decompose(abs(a))[1]) // 3
    shifts = (3 * m, 2 * m, m, 0)
    top = max(_decompose(abs(v))[1] + sh
              for v, sh in zip((a, b, c, d), shifts) if v != 0.0)
    a, b, c, d = (_scale2(v, sh - top) for v, sh in zip((a, b, c, d), shifts))
    if a == 0.0: # a root beyond the float range
        raise OverflowError(
            "coefficients span too wide a range, or a root exceeds the float range")
    if d == 0.0: # d underflowed: a root is (almost) 0
        ys = sorted([r + 0.0 for r in _quad_core(c, b, a)] + [0.0])
    else:
        ys = _cubic_core(d, c, b, a)
    return [_scale2(y, m) for y in ys]