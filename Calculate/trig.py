from .validation import *
from .registry import REGISTRY
from .constants import *
from .roots import _sqrt
from .float_helpers import _split

def _clean(value, eps=1e-14):
    """Reduces values below eps in magnitude to 0."""
    return 0.0 if abs(value) < eps else value

def _reduce_angle(z):
    """Return (n, r) with z = n*(pi/2) + r and r in [-pi/4, pi/4].
       Reduction is accurate to |z| within 1.6 million."""
    n = round(z * INV_PIO2)
    r = z - n * PIO2_1
    r -= n * PIO2_2
    r -= n * PIO2_3
    r -= n * PIO2_3T
    return n, r

def _cordic_cos_sin(z):
    """Return (cos z, sin z) for an angle z in radians, using CORDIC.
    
    Reduces z to [-pi/4, pi/4] with extended precision pi/2. 
    Starts from a vector rotated by n quarter-turns 
    Performs CORDIC_ITERATIONS rotations. CORDIC_K must be the 
    product of 1/sqrt(1 + 2^-2i) over those iterations (pre-computed).
    """

    n, z = _reduce_angle(z)
    x, y = CORDIC_START[n % 4]

    # Main loop - converge on exact angle
    for i in range(CORDIC_ITERATIONS):
        t = 2.0 ** -i
        d = 1 if z >= 0 else -1
        x, y, z = x - d * y * t, y + d * x * t, z - d * CORDIC_ARCTANS[i]
    return _clean(x), _clean(y)

@REGISTRY.register("sine", "Sine", 1)
def sine(x):
    """Return sine of angle x (radians). x must be real."""
    x = check_real(x, "x")
    return _cordic_cos_sin(x)[1]

@REGISTRY.register("cosine", "Cosine", 1)
def cosine(x):
    """Return cosine of angle x (radians). x must be real."""
    x = check_real(x, "x")
    return _cordic_cos_sin(x)[0]

@REGISTRY.register("tangent", "Tangent", 1)
def tangent(x):
    """Return tangent of angle x (radians). x must be real and not an odd multiple of pi/2."""
    x = check_real(x, "x")
    cordic_result = _cordic_cos_sin(x)
    ensure_not_all(0, [cordic_result[0]])
    return cordic_result[1] / cordic_result[0]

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
    