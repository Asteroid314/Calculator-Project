from . import settings
from ..Calculate.complex import Complex
from ..Calculate.rational import Rational

# Above this size a fraction is left out: it would be thousands of digits long,
# and Python refuses to convert integers of more than 4300 digits to text
_MAX_FRACTION_BITS = 10000


def _real(x):
    """An int or float in the chosen format."""
    n = settings.decimal_places
    try:
        s = f"{x:.{n}f}" if settings.number_format == "fixed" else f"{x:.{n}e}"
    except OverflowError:
        return str(x)
    if s.startswith("-") and not s.split("e")[0].strip("-0."):
        s = s[1:]
    return s

def _exact(x: Rational) -> str:
    """An exact answer from a solver. Whole numbers print plainly; other values
    print as fraction and decimal in auto format, else as a decimal only."""
    whole = x.denominator == 1
    if whole and abs(x.numerator) < 10 ** 15:
        return str(x.numerator)
    if not whole and settings.number_format != "auto":
        return _real(x)
    try:
        decimal = x.decimal_text()
    except OverflowError:
        return f"{x:.16e}"
    bits = x.numerator.bit_length() + x.denominator.bit_length()
    if whole or bits > _MAX_FRACTION_BITS:
        return decimal
    return f"{x} ({decimal})"

def format_number(x):
    """Text for a result, following the number format and decimal places in settings."""
    if isinstance(x, Rational):
        return _exact(x)
    holds_exact = isinstance(x, (list, tuple)) and any(isinstance(v, Rational) for v in x)
    if settings.number_format == "auto" and not holds_exact:
        return str(x)
    if isinstance(x, (list, tuple)):
        inner = ", ".join(format_number(v) for v in x)
        return "[" + inner + "]" if isinstance(x, list) else "(" + inner + ")"
    if isinstance(x, bool) or not isinstance(x, (int, float, Complex)):
        return str(x)
    if isinstance(x, Complex):
        sign = "-" if x.Im < 0 else "+"
        return f"{_real(x.Re)} {sign} {_real(abs(x.Im))}i"
    return _real(x)