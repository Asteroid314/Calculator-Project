from . import settings
from ..Calculate.complex import Complex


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

def format_number(x):
    """Text for a result, following the number format and decimal places in settings."""
    if settings.number_format == "auto":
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