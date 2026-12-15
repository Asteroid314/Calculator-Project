from .constants import *

def _pow2(k):
    """Exact 2**k for -1074 <= k <= 1023 (integer k)."""
    base = 2.0 if k >= 0 else 0.5
    k = abs(k)
    r = 1.0
    while k:
        if k & 1:
            r *= base
        base *= base
        k >>= 1
    return r

def _scale2(x, k):
    """x * 2**k with correct overflow/underflow and rounding."""
    if k > 2200:
        k = 2200
    elif k < -2300:
        k = -2300
    while k > 1000:
        x *= TWO1000
        k -= 1000
    while k < -1000:
        x *= TWO_M1000
        k += 1000
    return x * _pow2(k)

def _decompose(a):
    """a > 0 finite -> (m, e) with a = m * 2**e, m in [sqrt(1/2), sqrt(2))."""
    e = 0
    while a >= TWO64:
        a *= TWO_M64
        e += 64
    while a < TWO_M64:
        a *= TWO64
        e -= 64
    while a >= 2.0:
        a *= 0.5
        e += 1
    while a < 1.0:
        a *= 2.0
        e -= 1
    if a > SQRT2:
        a *= 0.5
        e += 1
    return a, e

def _split(a):
    c = 134217729.0 * a
    hi = c - (c - a)
    return hi, a - hi

def _two_prod(a, b):
    """(p, err) with a*b == p + err exactly."""
    p = a * b
    ah, al = _split(a)
    bh, bl = _split(b)
    err = ((ah * bh - p) + ah * bl + al * bh) + al * bl
    return p, err

def _two_sum(a, b):
    """(s, err) with a + b == s + err exactly."""
    s = a + b
    bb = s - a
    return s, (a - (s - bb)) + (b - bb)