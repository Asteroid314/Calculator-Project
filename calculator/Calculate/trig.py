from .registry import REGISTRY
from .conversions import _prepare
from .float_helpers import _split, _two_prod
from .roots import _sqrt
from .constants import (INV_PIO2, PIO2_1, PIO2_2, PIO2_3, PIO2_3T, 
                        RAD_HI, RAD_LO, GRAD_HI, GRAD_LO)
from ..Lexer_parser_interpreter import settings

_S = (-0.16666666666666666, 0.008333333333333333, -0.0001984126984126984,
      2.7557319223985893e-06, -2.505210838544172e-08, 1.6059043836821613e-10,
      -7.647163731819816e-13, 2.8114572543455206e-15, -8.22063524662433e-18)
_C = (0.041666666666666664, -0.001388888888888889, 2.48015873015873e-05,
      -2.755731922398589e-07, 2.08767569878681e-09, -1.1470745597729725e-11,
      4.779477332387385e-14, -1.5619206968586225e-16)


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

def _cos_sin_turn(x, turn, hi, lo):
    """(cos, sin) of x in a unit where one full turn is `turn` (360 degrees, 400 
    gradians), x a finite float of any size. hi + lo is one unit in radians."""
    if x == 0.0:
        return 1.0, x
    quarter = turn / 4.0
    a = -x if x < 0.0 else x
    t = a % turn
    n = round(t / quarter)
    r = t - quarter * n
    if r == 0.0:
        c, s = 1.0, 0.0
    else:
        z, e = _two_prod(r, hi)
        c, s = _kernel(z, e + r * lo)
    c, s = _quadrant(n, c, s)
    return (c, -s) if x < 0.0 else (c, s)

def _cos_sin_deg(x):
    """(cos, sin) of x degrees."""
    return _cos_sin_turn(x, 360.0, RAD_HI, RAD_LO)

def _cos_sin_grad(x):
    """(cos, sin) of x gradians."""
    return _cos_sin_turn(x, 400.0, GRAD_HI, GRAD_LO)

MAX_RADIANS = 3.2e6

def _cos_sin(x):
    """(cos, sin) of the angle x, in the current angle unit."""
    x = _prepare(x)
    unit = settings.angle_unit
    if unit == "degree":
        return _cos_sin_deg(x)
    if unit == "gradian":
        return _cos_sin_grad(x)
    if unit == "radian":
        if not -MAX_RADIANS <= x <= MAX_RADIANS:
            raise ValueError(
                f"angle must be within {MAX_RADIANS:g} radians (use degrees or gradians for larger angles)")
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
    multiples of 90 degrees (100 gradians)."""
    c, s = _cos_sin(x)
    if c == 0.0:
        raise ValueError("tangent is undefined at odd multiples of 90 degrees (100 gradians)")
    t = s / c
    return t if t != 0.0 else x * 0.0

_P = (1.66666666666666657415e-01, -3.25565818622400915405e-01, 2.01212532134862925881e-01,
      -4.00555345006794114027e-02, 7.91534994289814532176e-04, 3.47933107596021167570e-05)
_Q = (-2.40339491173441421878e+00, 2.02094576023350569471e+00,
      -6.88283971605453293030e-01, 7.70381505559019352791e-02)

_PIO2_HI = 1.5707963267948966
_PIO2_LO = 6.123233995736766e-17
_PIO4_HI = 0.7853981633974483
_TINY = 2.0 ** -26

_UNITS = {
    "radian": (1.0, 0.0, 1.5707963267948966, 0.5235987755982989),
    "degree": (57.29577951308232, -1.9878495670576283e-15, 90.0, 30.0),
    "gradian": (63.66197723675813, 9.492459733141914e-16, 100.0, 33.333333333333336),
}

def _ratio(t):
    """p(t) / q(t)"""
    p = t * (_P[0] + t * (_P[1] + t * (_P[2] + t * (_P[3] + t * (_P[4] + t * _P[5])))))
    q = 1.0 + t * (_Q[0] + t * (_Q[1] + t * (_Q[2] + t * _Q[3])))
    return p / q

def _asin_rad(ax):
    """asin of a float 0 < ax < 1 in radians, as (hi, lo)."""
    if ax < 0.5:
        if ax < _TINY:
            return ax, ax * ax * ax / 6.0
        m = ax * _ratio(ax * ax)
        hi = ax + m
        return hi, (ax - hi) + m
    t = (1.0 - ax) * 0.5
    r = _ratio(t)
    s = _sqrt(t)
    if ax >= 0.975:
        base, v = _PIO2_HI, 2.0 * (s + s * r) - _PIO2_LO
    else:
        w = _split(s)[0]
        c = (t - w * w) / (s + w)
        base, v = _PIO4_HI, (2.0 * s * r - (_PIO2_LO - 2.0 * c)) - (_PIO4_HI - 2.0 * w)
    hi = base - v
    return hi, (base - hi) - v

@REGISTRY.register("arcsine", "Inverse sine", 1)
def arcsine(x):
    """Arcsine of x (-1 <= x <= 1) in the current angle unit."""
    x = _prepare(x)
    if not -1.0 <= x <= 1.0:
        raise ValueError("arcsine is only defined for -1 <= x <= 1")
    unit = _UNITS.get(settings.angle_unit)
    if unit is None:
        raise ValueError(f"unknown angle unit {settings.angle_unit!r}")
    hi, lo, quarter, sixth = unit
    ax = -x if x < 0.0 else x
    if ax == 0.0:
        return x
    if ax == 1.0:
        result = quarter
    elif ax == 0.5:
        result = sixth
    else:
        r_hi, r_lo = _asin_rad(ax)
        if hi == 1.0:
            result = r_hi
        else:
            p, e = _two_prod(r_hi, hi)
            result = p + (e + (r_hi * lo + r_lo * hi))
    return -result if x < 0.0 else result
