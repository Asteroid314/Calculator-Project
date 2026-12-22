from ..Calculate.constants import INF
from .polynomial_solver import _quadratic_roots, _cubic_roots
from ..Calculate.float_helpers import _two_sum, _two_prod
from .errors import *
from .quartic import _quartic_roots
from ..Calculate.rational import Rational

class _AllReals:
    """Marker returned by solve() for the zero polynomial: every number is a 
    root."""
    __slots__ = ()

    def __repr__(self):
        return "ALL_REALS"

ALL_REALS = _AllReals()

class Polynomial:
    """A real polynomial of degree 0 to 3, stored constant term first:
    e.g. Polynomial([5, -1, 0, 2]) is 2x^3 - x + 5. Instances are immutable.
    
    solve() returns real roots; str() prints the polynomial.
    """

    __slots__ = ("degree", "coefficients")
    MAX_DEGREE = 4

    def __init__(self, coefficients, degree=None):
        self.coefficients = coefficients
        if degree is None and isinstance(coefficients, (list, tuple)):
            degree = len(coefficients) - 1
        self.degree = degree
        self.validate()
        self.coefficients = tuple(coefficients)

    def validate(self):
        """Raise TypeError/ValueError unless polynomial is valid.
        
        Requires: coefficients is a non-empty list of finite real
        numbers (constant term first); degree is an int with
        0 <= degree <= 6 and len(coefficients) == degree + 1;
        the leading coefficient is non-zero, except for the zero
        polynomial which has degree 0. Returns None.
        """
        coefficients = self.coefficients
        degree = self.degree

        if not isinstance(coefficients, (list, tuple)):
            raise TypeError("coefficients must be a list or tuple")
        if len(coefficients) == 0:
            raise ValueError("coefficients cannot be empty")

        if isinstance(degree, bool) or not isinstance(degree, int):
            raise TypeError("degree must be an integer")
        if degree < 0:
            raise ValueError("degree cannot be negative")
        if degree > self.MAX_DEGREE:
            raise ValueError(f"degree cannot exceed {self.MAX_DEGREE}")
        if len(coefficients) != degree + 1:
            raise ValueError(
                f"degree {degree} needs {degree + 1} coefficients, "
                f"got {len(coefficients)}"
            )

        for i, c in enumerate(coefficients):
            if isinstance(c, bool) or not isinstance(c, (int, float, Rational)):
                raise TypeError(f"coefficient {i} must be a real number")
            try:
                f = float(c)
            except OverflowError:
                raise ValueError(f"coefficient {i} is too large") from None
            if not -INF < f < INF:
                raise ValueError(f"coefficient {i} must be finite")
            if f == 0.0 and c != 0: # The float solvers would treat it as zero
                raise ValueError(f"coefficient {i} is too small")

        if degree > 0 and coefficients [-1] == 0:
            raise ValueError("leading coefficient cannot be zero")

    def solve(self):
        """Real roots in ascending order; a repeated root appears once per repeat.
        The root of a degree 1 polynomial with Rational coefficients is exact.
        
        Non-zero constant: [] (no roots). Zero polynomial: ALL_REALS. 
        Root beyond float range becomes inf or -inf; OverflowError possible if
        coefficients span an extreme range.
        """
        if self.is_zero:
            return ALL_REALS
        if self.degree == 0:
            return []
        if self.degree == 1:
            return self._solve_linear()
        if self.degree == 2:
            return self._solve_quadratic()
        if self.degree == 3:    
            return self._solve_cubic()
        return self._solve_quartic()

    def _solve_linear(self):
        c0, c1 = self.coefficients
        return [-c0 / c1]

    def _solve_quadratic(self):
        c, b, a = (float(v) for v in self.coefficients)
        return _quadratic_roots(c, b, a)

    def _solve_cubic(self):
        d, c, b, a = (float(v) for v in self.coefficients)
        return _cubic_roots(d, c, b, a)

    def _solve_quartic(self):
        e, d, c, b, a = (float(v) for v in self.coefficients)
        return _quartic_roots(e, d, c, b, a)

    @property
    def is_zero(self):
        return self.degree == 0 and self.coefficients[0] == 0

    def evaluate(self, x):
        """p(x) for a finite real x."""
        if isinstance(x, bool) or not isinstance(x, (int, float)):
            raise TypeError("x must be a real number")
        try:
            x = float(x)
        except OverflowError:
            raise ValueError("x is too large") from None
        if not -INF < x < INF:
            raise ValueError("x must be finite")
        coeffs = [float(c) for c in self.coefficients]
        s, r = coeffs[-1], 0.0
        for c in reversed(coeffs[:-1]):
            p, pe = _two_prod(s, x)
            s, se = _two_sum(p, c)
            r = r * x + (pe + se)
        v = s + r
        if v - v == 0.0:
            return v
        v = coeffs[-1]
        for c in reversed(coeffs[:-1]):
            v = v * x + c
        return v

    __call__ = evaluate

    @staticmethod
    def _num(v) -> str:
        """A coefficient as it appears in the printed polynomial."""
        if isinstance(v, Rational) and v.denominator != 1:
            return v.coefficient_text()
        f = float(v)
        if abs(f) < 1e15 and f == int(f):
            return str(int(f))
        return repr(f)

    def __str__(self):
        """e.g. 2x^3 - x + 5"""
        terms = []
        for power in range(self.degree, -1, -1):
            c = self.coefficients[power]
            if c == 0:
                continue
            mag = self._num(abs(c))
            if power == 0:
                body = mag
            else:
                x = "x" if power == 1 else f"x^{power}"
                if "/" in mag: # Brackets keep (1/3)x from reading as 1/(3x)
                    mag = f"({mag})"
                body = x if mag == "1" else mag + x
            terms.append(("-" if c < 0 else "+", body))
        if not terms:
            return "0"
        text = ("-" if terms [0][0] == "-" else "") + terms[0][1]
        for sign, body in terms[1:]:
            text += f" {sign} {body}"
        return text

    def __repr__(self):
        return f"Polynomial({list(self.coefficients)!r})"

    def __eq__(self, other):
        if not isinstance(other, Polynomial):
            return NotImplemented
        return self.coefficients == other.coefficients

    def __hash__(self):
        return hash(self.coefficients)