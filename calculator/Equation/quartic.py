from ..Calculate.float_helpers import _decompose, _scale2, _two_prod, _two_sum
from .polynomial_solver import _cubic_roots

_TOO_WIDE = "coefficients span too wide a range, or a root exceeds the float range"


def _dd(co, x):
    """co[0]*x**4 + ... + co[4]. Used to decide signs reliably."""
    s, r = co[0], 0.0
    for c in co[1:]:
        p, pe = _two_prod(s, x)
        s, se = _two_sum(p, c)
        r = r * x + (pe + se)
    return s + r

def _slope(co, x):
    a, b, c, d, _ = co
    return ((4.0 * a * x + 3.0 * b) * x + 2.0 * c) * x + d

def _eval(co, x):
    """(v, step): v has the sign of f(x) and step is f(x)/f'(x) (None if f'(x)
    is 0). For huge |x|, v is f(x) divided by a positive power of two."""
    if -1e18 < x < 1e18:
        v, s = _dd(co, x), _slope(co, x)
        return v, (v / s if s != 0.0 else None)
    k = _decompose(abs(x))[1]
    u = _scale2(x, -k) # u is about 1
    sc = (co[0], _scale2(co[1], -k), _scale2(co[2], -2 * k), 
          _scale2(co[3], -3 * k), _scale2(co[4], -4 * k))
    v, s = _dd(sc, u), _slope(sc, u) # f(x) / 2**(4*k), f'(x) / 2**(3*k)
    return v, (_scale2(v / s, k) if s != 0.0 else None)

def _bracketed_root(co, lo, hi):
    """Root between lo and hi, where f changes sign and is monotone.
    Newton's method, falling back to bisection wherever Newton leaves the 
    bracket."""
    flo = _eval(co, lo)[0]
    fhi = _eval(co, hi)[0]
    if flo == 0.0:
        return lo
    if fhi == 0.0:
        return hi
    lo_positive = flo > 0.0
    x = lo if abs(_slope(co, lo)) >= abs(_slope(co, hi)) else hi # start where steepest
    for _ in range(4000):
        mid = 0.5 * lo + 0.5 * hi
        if mid <= lo or mid >= hi: # lo and hi are neighbouring floats
            break
        v, step = _eval(co, x)
        if v == 0.0:
            return x
        if (v > 0.0) == lo_positive:
            lo = x
        else:
            hi = x
        xn = x - step if step is not None else mid
        x = xn if lo < xn < hi else 0.5 * lo + 0.5 * hi
    return lo if abs(_eval(co, lo)[0]) <= abs(_eval(co, hi)[0]) else hi

def _quartic_core(co):
    """Real roots of co[0]*x**4 + ... + co[4], ascending, for balanced 
    coefficients (see _quartic_roots). co[0] and co[4] are not 0."""
    if co[0] < 0.0:
        co = tuple(-v for v in co)
    a, b, c, d, e = co
    R = 2.0 * (1.0 + max(abs(b), abs(c), abs(d), abs(e)) / a) # every real root is inside (-R, R)
    if R == float("inf"):
        raise OverflowError(_TOO_WIDE)
    # f is monotone between its turning points: the roots of f' (a cubic).
    # Group equal turning points: a turning point repeated k times that is also
    # a root of f makes a root of multiplicity k + 1.
    turns = []
    for t in _cubic_roots(d, 2.0 * c, 3.0 * b, 4.0 * a):
        if turns and turns[-1][0] == t:
            turns[-1][1] += 1
        else:
            turns.append([t, 1])
    roots = []
    px = -R
    ps = _eval(co, px)[0]
    for x, k in turns + [[R, 0]]:
        s = _eval(co, x)[0]
        if ps != 0.0 and s != 0.0 and (ps > 0.0) != (s > 0.0):
            roots.append(_bracketed_root(co, px, x)) # exactly one root in (px, x)
        if s == 0.0 and k > 0:
            roots.extend([x] * (k + 1))
        px, ps = x, s
    return roots

def _quartic_roots(e, d, c, b, a):
    """Real roots of a*x**4 + b*x**3 + c*x**2 + d*x + e (a != 0), ascending.
    A repeated root is listed once per repeat."""
    if e == 0.0: # x * (a*x**3 + b*x**2 + c*x + d)
        return sorted([r + 0.0 for r in _cubic_roots(d, c, b, a)] + [0.0])
    # Balance: substitute x = 2**m * y so that |a * 2**(4m)| and |e| are about
    # equal, then scale so the largest coefficient is about 1. Roots are y * 2**m.
    m = (_decompose(abs(e))[1] - _decompose(abs(a))[1]) // 4
    shifts = (4 * m, 3 * m, 2 * m, m, 0)
    top = max(_decompose(abs(v))[1] + sh
              for v, sh in zip((a, b, c, d, e), shifts) if v != 0.0)
    co = tuple(_scale2(v, sh - top) for v, sh in zip((a, b, c, d, e), shifts))
    if co[0] == 0.0: # a root beyond the float range
        raise OverflowError(_TOO_WIDE)
    if co[4] == 0.0: # e underflowed: a root is (almost) 0
        ys = sorted([r + 0.0 for r in _cubic_roots(co[3], co[2], co[1], co[0])] + [0.0])
    else:
        ys = _quartic_core(co)
    return [_scale2(y, m) + 0.0 for y in ys]
