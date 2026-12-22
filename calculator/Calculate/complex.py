from .registry import REGISTRY
from .validation import *
from .roots import _sqrt
from .float_helpers import _two_prod, _two_sum

_UP = 2.0 ** 600
_DOWN = 2.0 ** -600


class Complex:
    def __init__(self, re: int | float, im: int | float):
        self.Re = re
        self.Im = im

    def display_value(self) -> str:
        """The number as text in the form a + bi, a = real part, b = imaginary part."""
        sign = "-" if self.Im < 0 else "+"
        return f"{self.Re} {sign} {abs(self.Im)}i"

    def __str__(self):
        return self.display_value()

    def __repr__(self):
        return f"Complex({self.Re!r}, {self.Im!r})"


def _parts(x):
    """(real, imaginary) of a Complex or a real number. Raises if x is not a finite number."""
    if isinstance(x, Complex):
        re, im = x.Re, x.Im
    elif isinstance(x, (int, float)) and not isinstance(x, bool):
        re, im = x, 0
    else:
        raise TypeError("complex operations need numbers")
    if re - re != 0 or im - im != 0:
        raise ValueError("complex operands must be finite")
    return re, im


def _clean(part):
    """A float with a whole value becomes an int."""
    if isinstance(part, float) and part % 1 == 0 and -2 ** 53 <= part <= 2 ** 53:
        return int(part)
    return part


def _tidy(re, im):
    """The result as a real number if the imaginary part is 0, otherwise as a Complex."""
    if re - re != 0 or im - im != 0:
        raise OverflowError("the result is too large")
    re, im = _clean(re), _clean(im)
    return re if im == 0 else Complex(re, im)


def _scaled(*values):
    """Whole numbers n_i and one exponent e, with values[i] == n_i * 2**e exactly (values are ints or floats)."""
    pairs = []
    for x in values:
        if isinstance(x, int):
            pairs.append((x, 0))
        else:
            n, d = x.as_integer_ratio()
            pairs.append((n, 1 - d.bit_length()))
    e = min(k for _, k in pairs)
    return [n << (k - e) for n, k in pairs], e


def _ratio(num, exp, den=1):
    """(num * 2**exp) / den as a float, correctly rounded (num and den are ints)."""
    if exp >= 0:
        num <<= exp
    else:
        den <<= -exp
    try:
        return num / den
    except OverflowError:
        raise OverflowError("the result is too large") from None


def _all_int(*values):
    for x in values:
        if not isinstance(x, int):
            return False
    return True


@REGISTRY.register("complex_real", "The real part of a complex number", 1)
def complex_real(x):
    return _clean(_parts(x)[0])


@REGISTRY.register("complex_imaginary", "The imaginary part of a complex number", 1)
def complex_imaginary(x):
    return _clean(_parts(x)[1])


@REGISTRY.register("complex_conjugate", "The complex conjugate", 1)
def complex_conjugate(x):
    re, im = _parts(x)
    return _tidy(re, 0 - im)


@REGISTRY.register("complex_add", "Complex addition", 2)
def complex_add(x, y):
    (a, b), (c, d) = _parts(x), _parts(y)
    return _tidy(a + c, b + d)


@REGISTRY.register("complex_subtract", "Complex subtraction", 2)
def complex_subtract(x, y):
    (a, b), (c, d) = _parts(x), _parts(y)
    return _tidy(a - c, b - d)


@REGISTRY.register("complex_multiply", "Complex multiplication", 2)
def complex_multiply(x, y):
    (a, b), (c, d) = _parts(x), _parts(y)
    if _all_int(a, b, c, d):
        return _tidy(a * c - b * d, a * d + b * c)
    (A, B, C, D), e = _scaled(a, b, c, d)
    return _tidy(_ratio(A * C - B * D, 2 * e), _ratio(A * D + B * C, 2 * e))


@REGISTRY.register("complex_divide", "Complex division", 2)
def complex_divide(x, y):
    (a, b), (c, d) = _parts(x), _parts(y)
    if c == 0 and d == 0:
        raise ValueError("cannot divide by zero")
    (A, B, C, D), e = _scaled(a, b, c, d)
    den = C * C + D * D
    return _tidy(_ratio(A * C + B * D, 0, den), _ratio(B * C - A * D, 0, den))


def _hypot(a, b):
    """sqrt(a*a + b*b) for finite floats a, b >= 0."""
    big = max(a, b)
    if big == 0:
        return 0.0
    scale = 1.0
    if big > 1e150:
        a, b, scale = a * _DOWN, b * _DOWN, _UP
    elif big < 1e-150:
        a, b, scale = a * _UP, b * _UP, _DOWN
    p1, e1 = _two_prod(a, a)
    p2, e2 = _two_prod(b, b)
    hi, e3 = _two_sum(p1, p2)
    lo = e1 + e2 + e3
    r = _sqrt(hi)
    p, e = _two_prod(r, r)
    r += ((hi - p) - e + lo) / (2.0 * r)
    return r * scale


@REGISTRY.register("complex_absolute", "The modulus (size) of a complex number", 1)
def complex_absolute(x):
    re, im = _parts(x)
    if isinstance(re, int) and isinstance(im, int):
        n = re * re + im * im
        if n < 2 ** 104:
            r = int(_sqrt(float(n)))
            for c in (r - 1, r, r + 1):
                if c * c == n:
                    return c
    result = _hypot(float(abs(re)), float(abs(im)))
    if result - result != 0:
        raise OverflowError("the result is too large")
    return _clean(result)


@REGISTRY.register("complex_sqrt_negative", "The square root of a negative real number, as an imaginary number", 1)
def complex_sqrt_negative(x):
    re, im = _parts(x)
    if im != 0 or re >= 0:
        raise ValueError("expected a negative real number")
    return _tidy(0, _sqrt(float(0 - re)))


def _multiply_pairs(p, q):
    return p[0] * q[0] - p[1] * q[1], p[0] * q[1] + p[1] * q[0]


def _exact_power(A, B, k):
    """(A + Bi)**k for whole numbers A, B and k >= 0, by repeated squaring."""
    result, base = (1, 0), (A, B)
    while k:
        if k & 1:
            result = _multiply_pairs(result, base)
        k >>= 1
        if k:
            base = _multiply_pairs(base, base)
    return result


@REGISTRY.register("complex_power", "A complex number to a whole-number power", 2)
def complex_power(x, y):
    (a, b), (c, d) = _parts(x), _parts(y)
    if d != 0 or c % 1 != 0:
        raise ValueError("a complex number can only be raised to a whole number power")
    n = int(c)
    if a == 0 and b == 0:
        if n == 0:
            raise ValueError("0 to the power 0 is undefined")
        if n < 0:
            raise ValueError("cannot divide by zero")
        return 0
    (A, B), e = _scaled(a, b)
    if abs(n) <= 1000 and max(A.bit_length(), B.bit_length()) * abs(n) <= 100000:
        P, Q = _exact_power(A, B, abs(n))
        if n >= 0:
            if _all_int(a, b):
                return _tidy(P, Q)
            return _tidy(_ratio(P, e * n), _ratio(Q, e * n))
        den = P * P + Q * Q
        return _tidy(_ratio(P, e * n, den), _ratio(-Q, e * n, den)) # 2**(-e*|n|) is 2**(e*n)
    a, b = float(a), float(b)
    result, base, k = (1, 0), (a, b), abs(n)
    while k:
        if k & 1:
            result = _multiply_pairs(result, base)
        k >>= 1
        if k:
            base = _multiply_pairs(base, base)
    if result[0] - result[0] != 0 or result[1] - result[1] != 0:
        raise OverflowError("the result is too large")
    if n < 0:
        return complex_divide(1, Complex(result[0], result[1]))
    return _tidy(result[0], result[1])
