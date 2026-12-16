from .validation import *
from .registry import REGISTRY
from .constants import _S, _C
from .conversions import _prepare
from .roots import _sqrt
from .float_helpers import _split, _two_prod
from Lexer_parser_interpreter import settings

# Radian reduction is exact for |angle| below 2**21 * (pi/2) = 3.29 million
MAX_RADIANS = 3.2e6

def _kernel(z, zlo=0.0):
    """(cos, sin) of z + zlo for |z| up to about 0.8 (zlo is a tiny extra angle)."""
    w = z * z
    p = _S[8]
    for k in range(7, -1, -1):
        p = p * w + _S[k]
    q = _C[7]
    for k in range(6, -1, -1):
        q = q * w + _C[k]
    s = z + (z * w) * p
    c = 1.0 - (0.5 * w - (w * w) * q)
    if zlo != 0.0:
        s, c = s + zlo * c, c - zlo * s
    return c, s

def _quadrant(n, c, s):
    """(cos, sin) of (angle + n quarter-turns) from (cos, sin) of the angle."""
    n %= 4
    if n == 0:
        return c, s
    if n == 1:
        return 0.0 - s, c
    if n == 2:
        return 0.0 - c, 0.0 - s
    return s, 0.0 - c

def _cos_sin_rad(z):
    """(cos z, sin z) for z in radians, |z| below about 1.6 million."""
    n = round(z * INV_PIO2)
    r = z - n * PIO2_1
    r -= n * PIO2_2
    r -= n * PIO2_3
    r -= n * PIO2_3T
    c, s = _kernel(r)
    return _quadrant(n, c, s)

def _cos_sin_deg(x):
    """(cos, sin) of x degrees, x a finite float of any size.
    
    x mod 360 and then mod 90 are exact, so multiples of 90 
    give exact 0 and +-1, then the remainder (at most 45 degrees)
    is converted to radians as a hi + lo pair."""
    if x == 0.0:
        return 1.0, x
    a = -x if x < 0.0 else x
    t = a % 360.0
    n = round(t / 90.0)
    r = t - 90.0 * n
    if r == 0.0:
        c, s = 1.0, 0.0
    else:
        z, e = _two_prod(r, RAD_HI)
        c, s = _kernel(z, e + r * RAD_LO)
    c, s = _quadrant(n, c, s)
    return (c, -s) if x < 0.0 else (c, s)

def _cos_sin(x):
    """(cos, sin) of the angle x, in the current angle unit."""
    x = _prepare(x)
    unit = settings.angle_unit
    if unit == "degree":
        return _cos_sin_deg(x)
    if unit == "radian":
        if not -MAX_RADIANS <= x <= MAX_RADIANS:
            raise ValueError(
                f"angle must be within {MAX_RADIANS:g} radians (use degrees for larger angles)")
        return _cos_sin_rad(x)
    raise ValueError(f"unknown angle unit {unit!r}")

@REGISTRY.register("sine", "Sine", 1)
def sine(x):
    """Sine of x in the current angle unit."""
    return _cos_sin(x)[1]

@REGISTRY.register("cosine", "Cosine", 1)
def cosine(x):
    """Cosine of x in the current angle unit."""
    return _cos_sin(x)[0]

@REGISTRY.register("tangent", "Tangent", 1)
def tangent(x):
    """Tangent of x in the current angle unit. Undefined (ValueError) at odd
    multiples of 90 degrees."""
    c, s = _cos_sin(x)
    if c == 0.0:
        raise ValueError("tangent is undefined at odd multiples of 90 degrees")
    t = s / c
    return t if t != 0.0 else x * 0.0

def _arcsine(x):
    """Core routine. Requires a float with -1 <= x <= 1 (validated by 
    arcsine)."""
    negative = x < 0.0
    ax = -x if negative else x

    if ax < 0.5:
        if ax < 2.0 ** -26:
            return x
        t = ax * ax
        p = t * (ASIN_P0 + t * (ASIN_P1 + t * (ASIN_P2 + t * (ASIN_P3 + t * (ASIN_P4 + t * ASIN_P5)))))
        q = 1.0 + t * (ASIN_Q1 + t * (ASIN_Q2 + t * (ASIN_Q3 + t * ASIN_Q4)))
        result = ax + ax * (p / q)
    else:
        t = (1.0 - ax) * 0.5
        p = t * (ASIN_P0 + t * (ASIN_P1 + t * (ASIN_P2 + t * (ASIN_P3 + t * (ASIN_P4 + t * ASIN_P5)))))
        q = 1.0 + t * (ASIN_Q1 + t * (ASIN_Q2 + t * (ASIN_Q3 + t * ASIN_Q4)))
        s = _sqrt(t)
        if ax >= 0.975:
            result = PIO2_HI - (2.0 * (s + s * (p / q)) - PIO2_LO)
        else:
            w = _split(s)[0]
            c = (t - w * w) / (s + w)
            r = p / q
            result = PIO4_HI - ((2.0 * s * r - (PIO2_LO - 2.0 * c)) - (PIO4_HI - 2.0 * w))

    return -result if negative else result

@REGISTRY.register("arcsine", "Arcsine", 1)
def arcsine(x):
    """Return arcsine (radians) of x. x must be real and -1 <= x <= 1."""
    x = check_real(x, "x")
    ensure_domain(x, 1)
    return _arcsine(float(x))
    