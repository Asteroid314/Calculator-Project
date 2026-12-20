from .registry import REGISTRY
from .validation import *
from .constants import *
from .float_helpers import _scale2, _decompose, _pow2, _two_prod

_K = float(1 << 108)
_U51 = 1.0 / float(1 << 51)
_U52 = 1.0 / float(1 << 52)
_U53 = 1.0 / float(1 << 53)

def _sqrt(s):
    """Requires a finite float s >= 0."""
    if s == 0.0:
        return 0.0
    scale, t = 1.0, s
    if t < 1e-3 or t > 1e3:
        for big, small, up, down in LEVELS:
            while t >= big:
                t *= small; scale *= up
            while t < small:
                t *= big; scale *= down
    while t >= 4.0:
        t *= 0.25; scale *= 2.0
    while t < 1.0:
        t *= 4.0; scale *= 0.5
    x = 0.5 * (1.0 + t)
    for _ in range(5):
        x = 0.5 * (x + t / x)
    p, e = _two_prod(x, x)
    x += ((t - p) - e) / (2.0 * x)
    for _ in range(3):
        p, e = _two_prod(x, x)
        d = int((t - p) * _K) - int(e * _K)
        hi = _U52 if x < 2.0 else _U51
        lo = _U53 if x == 1.0 else (_U52 if x <= 2.0 else _U51)
        if d >= int(x * hi * _K) + int(hi * hi * 0.25 * _K):
            x += hi
        elif d <= int(lo * lo * 0.25 * _K) - int(x * lo* _K):
            x -= lo
        else:
            break
    return x * scale

@REGISTRY.register("sqrt", "Square root", 1)
def sqrt(s):
    """Return principal square root of s (positive number whose square is s). s must be real and >= 0."""
    s = check_real(s, "s", allow_inf=True)
    [s] = ensure_range(0, INF, True, True, [s])
    res = _sqrt(s)
    if not res % 1: return int(res)
    else: return res

@REGISTRY.register("cbrt", "Cube root", 1)
def cbrt(s):
    """Return principal cube root of s (number whose cube is s). s must be real."""
    s = check_real(s, "s", allow_inf=True)

    if s == 0.0:
        return 0.0 # Prevent possible ZeroDivisionError

    negative = s < 0.0
    t = -s if negative else s

    # Scale t into [1, 8)
    scale = 1.0
    while t >= 8.0:
        t *= 0.125
        scale *= 2.0
    while t < 1.0:
        t *= 8.0
        scale *= 0.5

    # Starting guess (worst error about 11%)
    x = 1.0 + (t - 1.0) / 7.0

    # Newton's method
    for _ in range(5):
        x = x - (x - t / (x * x)) / 3.0

    result = x * scale
    if not result % 1: return -int(result) if negative else int(result)
    else: return -result if negative else result

def _ln_m(m):
    """ln(m) for m in [sqrt(1/2), sqrt(2)) via 2*atanh((m-1)/(m+1))."""
    f = (m - 1.0) / (m + 1.0)
    f2 = f * f
    p = 1.0 / 25.0
    for j in range(11, 0, -1):
        p = p * f2 + 1.0 / (2 * j + 1)
    return 2.0 * f + 2.0 * f * f2 * p

def _exp(w):
    """e**w, w finite."""
    k = round(w / 0.6931471805599453)
    r = (w - k * LN2_HI) - k * LN2_LO
    q = 1.0
    for i in range(16, 1, -1):
        q = 1.0 + q * r / i
    return _scale2(1.0 + r * q, k)

def _ipow(x, p):
    r = 1.0
    while p:
        if p & 1:
            r *= x
        x *= x
        p >>= 1
    return r

def _nth_root(s, n, polish=True):
    """Core routine. Requires validated input.
       I don't want to explain how this works."""
    if n < 0.0:
        return 1.0 / nth_root(s, -n, polish)
    if n == 1.0:
        return s
    if s == 0.0:
        return 0.0
    negative = s < 0.0

    a = -s if negative else s

    m, e = _decompose(a)
    lnm = _ln_m(m)

    # Saturate absurd results before doing exact arithmetic
    W = (e * 0.6931471805599453 + lnm) / n
    if W > 2000.0:
        return -float("inf") if negative else float("inf")
    if W < -2000.0:
        return -0.0 if negative else 0.0

    is_int = n == int(n) and n < 4503599627370496.0
    if is_int:
        N = int(n)
        k = round(e / n)
        d = e - k * N
        u = (d * LN2_HI + (d * LN2_LO + lnm)) / n
        x = _exp(u)
        if polish and N <= 1000:
            t = m * _pow2(d)
            for _ in range(2):
                x = x - (x - t / _ipow(x, N - 1)) / n
    else:
        k = round(e / n)
        if k != 0:
            p, err = _two_prod(float(k), n)
            d = (e - p) - err
        else:
            d = float(e)
        x = _exp((d * LN2_HI + (d * LN2_LO + lnm)) / n)

    r = _scale2(x, k)
    return -r if negative else r

@REGISTRY.register("nth_root", "n-th root", 2)
def nth_root(s, n, polish=True):
    """Return principal n-th root of s (number whose n-th power is s). s and n must satisfy various criteria (see validate_nth_root)."""
    s, n = validate_nth_root(s, n)
    return _nth_root(s, n, polish)