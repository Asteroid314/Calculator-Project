"""Exact rational numbers, used by the equation solvers."""

# Largest power of ten accepted in typed input. It covers the whole float range,
# and stops input such  as 1e999999999 from building an enormous integer.
MAX_EXPONENT = 400


def _gcd(a: int, b: int) -> int:
    """Greatest common divisor of two integers, by Euclid's algoithm."""
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a


def _is_digits(text: str) -> bool:
    """True if text is one or more of the digits 0 to 9."""
    return bool(text) and all(character in "0123456789" for character in text)


def _divide_half_even(n: int, d: int) -> int:
    """n / d rounded to the nearest integer, with ties going to the even one.
    n must not be negative and d must be positive."""
    quotient, remainder = divmod(n, d)
    if 2 * remainder > d or (2 * remainder == d and quotient % 2):
        quotient += 1
    return quotient


class Rational:
    """An exact fraction numerator / denominator. Instances are immutable.

    The fraction is always in lowest terms with a positive denominator.
    Arithmetic with an int or a Rational is exact. Arithmetic with a float
    gives a float, while comparison with a float is exact.
    """

    __slots__ = ("numerator", "denominator")

    def __init__(self, numerator: int = 0, denominator: int = 1):
        for part in (numerator, denominator):
            if isinstance(part, bool) or not isinstance(part, int):
                raise TypeError("numerator and denominator must be integers")
        if denominator == 0:
            raise ZeroDivisionError("the denominator cannot be zero")
        divisor = _gcd(numerator, denominator)
        if denominator < 0:
            divisor = -divisor  # Moves the sign onto the numerator
        self.numerator = numerator // divisor
        self.denominator = denominator // divisor

    @classmethod
    def parse(cls, text: str) -> "Rational":
        """The exact value of typed text such as 3, -0.1, .5, 1e-3 or 1/3.

        Raises ValueError if the text is not a number in one of those forms.
        """
        invalid = f"{text!r} is not a number"
        body = text.strip()
        sign = 1
        if body[:1] in ("+", "-"):
            sign = -1 if body[0] == "-" else 1
            body = body[1:]

        if "/" in body:  # A fraction of two whole numbers
            top, _, bottom = body.partition("/")
            if not (_is_digits(top) and _is_digits(bottom)):
                raise ValueError(invalid)
            if int(bottom) == 0:
                raise ValueError(f"{text!r} divides by zero")
            return cls(sign * int(top), int(bottom))

        mantissa, marker, exponent = body.replace("E", "e").partition("e")
        whole, _, fraction = mantissa.partition(".")
        digits = whole + fraction
        if not _is_digits(digits):
            raise ValueError(invalid)

        power = 0
        if marker:
            size = exponent[1:] if exponent[:1] in ("+", "-") else exponent
            if not _is_digits(size):
                raise ValueError(invalid)
            size = size.lstrip("0") or "0"
            # The length is tested first so that a huge exponent is never converted
            if len(size) > len(str(MAX_EXPONENT)) or int(size) > MAX_EXPONENT:
                raise ValueError(f"the exponent in {text!r} is too large")
            power = -int(size) if exponent[0] == "-" else int(size)

        power -= len(fraction)
        value = sign * int(digits)
        if power >= 0:
            return cls(value * 10 ** power)
        return cls(value, 10 ** -power)


    # --- Conversion -------------------------------------------------------

    def as_integer_ratio(self) -> tuple[int, int]:
        """(numerator, denominator), as int and float also provide."""
        return self.numerator, self.denominator

    def __float__(self) -> float:
        """The nearest float. Raises OverflowError if the value is too large."""
        return self.numerator / self.denominator

    def __bool__(self) -> bool:
        return self.numerator != 0

    @property
    def is_terminating(self) -> bool:
        """True if the value can be written as a decimal that ends."""
        rest = self.denominator
        for factor in (2, 5):
            while rest % factor == 0:
                rest //= factor
        return rest == 1

    # --- Arithmetic -------------------------------------------------------

    @staticmethod
    def _exact(value: object) -> "Rational | None":
        """value as a Rational if that can be done exactly, otherwise None."""
        if isinstance(value, Rational):
            return value
        if isinstance(value, int):
            return Rational(int(value))
        return None

    def __add__(self, other: object):
        if isinstance(other, float):
            return float(self) + other
        other = self._exact(other)
        if other is None:
            return NotImplemented
        return Rational(self.numerator * other.denominator
                        + other.numerator * self.denominator,
                        self.denominator * other.denominator)

    __radd__ = __add__

    def __neg__(self) -> "Rational":
        return Rational(-self.numerator, self.denominator)

    def __pos__(self) -> "Rational":
        return self

    def __abs__(self) -> "Rational":
        return Rational(abs(self.numerator), self.denominator)

    def __sub__(self, other: object):
        return self + -other

    def __rsub__(self, other: object):
        return -self + other

    def __mul__(self, other: object):
        if isinstance(other, float):
            return float(self) * other
        other = self._exact(other)
        if other is None:
            return NotImplemented
        return Rational(self.numerator * other.numerator,
                        self.denominator * other.denominator)

    __rmul__ = __mul__

    def __truediv__(self, other: object):
        if isinstance(other, float):
            return float(self) / other
        other = self._exact(other)
        if other is None:
            return NotImplemented
        return Rational(self.numerator * other.denominator,
                        self.denominator * other.numerator)

    def __rtruediv__(self, other: object):
        if isinstance(other, float):
            return other / float(self)
        other = self._exact(other)
        if other is None:
            return NotImplemented
        return other / self

    # --- Comparison -------------------------------------------------------

    def _sides(self, other: object) -> tuple | None:
        """A pair that compares the same way as self and other do, or None if
        other is not a number this class can be compared with."""
        if isinstance(other, float):
            if other - other != 0.0:  # Infinity or nan: any finite value will do
                return 0.0, other
        elif not isinstance(other, (int, Rational)):
            return None
        numerator, denominator = other.as_integer_ratio()
        return self.numerator * denominator, numerator * self.denominator

    def __eq__(self, other: object) -> bool:
        sides = self._sides(other)
        return NotImplemented if sides is None else sides[0] == sides[1]

    def __lt__(self, other: object) -> bool:
        sides = self._sides(other)
        return NotImplemented if sides is None else sides[0] < sides[1]

    def __le__(self, other: object) -> bool:
        sides = self._sides(other)
        return NotImplemented if sides is None else sides[0] <= sides[1]

    def __gt__(self, other: object) -> bool:
        sides = self._sides(other)
        return NotImplemented if sides is None else sides[0] > sides[1]

    def __ge__(self, other: object) -> bool:
        sides = self._sides(other)
        return NotImplemented if sides is None else sides[0] >= sides[1]

    def __hash__(self) -> int:
        # Equal numbers must have equal hashes, including an equal int or float
        if self.denominator == 1:
            return hash(self.numerator)
        try:
            nearest = float(self)
        except OverflowError:
            nearest = None
        if nearest is not None and nearest.as_integer_ratio() == self.as_integer_ratio():
            return hash(nearest)
        return hash(self.as_integer_ratio())

    # --- Text -------------------------------------------------------------

    def __str__(self) -> str:
        """e.g. '3' or '-1/3'"""
        if self.denominator == 1:
            return str(self.numerator)
        return f"{self.numerator}/{self.denominator}"

    def decimal_text(self) -> str:
        """The nearest float as Python prints it. A non-zero value too small for a
        float is given in scientific form instead of as 0.0. Raises OverflowError
        if the value is too large."""
        nearest = float(self)
        return repr(nearest) if nearest or not self else f"{self:.16e}"

    def coefficient_text(self) -> str:
        """How the value is written in a printed equation: a decimal if it
        terminates, otherwise a fraction."""
        if self.denominator != 1 and self.is_terminating:
            return self.decimal_text()
        return str(self)

    def __repr__(self) -> str:
        return f"Rational({self.numerator}, {self.denominator})"

    def __format__(self, spec: str) -> str:
        """'.Nf' and '.Ne' round the exact value, without going through a float.
        Any other non-empty spec formats the nearest float."""
        if not spec:
            return str(self)
        if spec[0] == "." and spec[-1] in "fe" and _is_digits(spec[1:-1]):
            places = int(spec[1:-1])
            return self._fixed(places) if spec[-1] == "f" else self._scientific(places)
        return format(float(self), spec)

    def _fixed(self, places: int) -> str:
        """The value with the given number of digits after the point."""
        scaled = _divide_half_even(abs(self.numerator) * 10 ** places, self.denominator)
        digits = str(scaled).rjust(places + 1, "0")
        if places:
            digits = digits[:-places] + "." + digits[-places:]
        return ("-" if self.numerator < 0 else "") + digits

    def _scientific(self, places: int) -> str:
        """The value as d.ddd...e+XX with the given number of digits after the point."""
        n, d = abs(self.numerator), self.denominator

        def at_least(power: int) -> bool:
            """True if n / d >= 10**power."""
            return n >= d * 10 ** power if power >= 0 else n * 10 ** -power >= d

        exponent, mantissa = 0, 0
        if n:
            # Estimate from the bit lengths (log10(2) is about 0.30103), then correct
            exponent = (n.bit_length() - d.bit_length()) * 30103 // 100000
            while not at_least(exponent):
                exponent -= 1
            while at_least(exponent + 1):
                exponent += 1
            shift = places - exponent
            if shift >= 0:
                mantissa = _divide_half_even(n * 10 ** shift, d)
            else:
                mantissa = _divide_half_even(n, d * 10 ** -shift)
            if mantissa == 10 ** (places + 1):  # Rounding carried into a new digit
                mantissa //= 10
                exponent += 1

        digits = str(mantissa).rjust(places + 1, "0")
        if places:
            digits = digits[0] + "." + digits[1:]
        sign = "-" if self.numerator < 0 else ""
        exponent_sign = "+" if exponent >= 0 else "-"
        return f"{sign}{digits}e{exponent_sign}{str(abs(exponent)).rjust(2, '0')}"
    