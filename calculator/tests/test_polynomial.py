"""Polynomial solver. Coefficients are listed constant term first."""
from ..Equation.polynomial import Polynomial, ALL_REALS

from .framework import test, known_failure, check, check_equal, check_close, check_raises


def check_roots(cases, tolerance=1e-9):
    """Check a list of (coefficients, expected roots) pairs."""
    for coefficients, expected in cases:
        try:
            check_close(Polynomial(coefficients).solve(), expected, tolerance)
        except Exception as error:
            raise type(error)(f"{coefficients}: {error}")


@test
def constants():
    check(Polynomial([0]).solve() is ALL_REALS, "0 = 0 is true for every number")
    check_equal(Polynomial([7]).solve(), [])


@test
def linear():
    check_roots([([-6, 2], [3]), ([5, 10], [-0.5])])


@test
def quadratic():
    check_roots([([-4, 0, 1], [-2, 2]), ([1, -2, 1], [1, 1]), ([1, 0, 1], []),
                 ([2, -3, 1], [1, 2]), ([0, -1, 1], [0, 1])])


@test
def cubic():
    check_roots([([-6, 11, -6, 1], [1, 2, 3]), ([-1, 3, -3, 1], [1, 1, 1]),
                 ([0, 0, 0, 1], [0, 0, 0]), ([0, -1, 0, 1], [-1, 0, 1])])


@test
def quartic():
    check_roots([([24, -50, 35, -10, 1], [1, 2, 3, 4]), ([4, -12, 13, -6, 1], [1, 1, 2, 2]),
                 ([1, -4, 6, -4, 1], [1, 1, 1, 1]), ([4, 0, -5, 0, 1], [-2, -1, 1, 2]),
                 ([2, 0, 3, 0, 1], [])])


@test
def very_large_and_very_small_values():
    check_close(Polynomial([-1e300, 0, 1]).solve(), [-1e150, 1e150])
    roots = Polynomial([-1e-300, 0, 1]).solve()
    check_close([root * 1e150 for root in roots], [-1, 1])
    check_close(Polynomial([1, -1e8, 1]).solve(), [1e-8, 1e8])


@test
def invalid_polynomials():
    check_raises(ValueError, Polynomial, [])
    check_raises(ValueError, Polynomial, [1, 0])              # leading zero
    check_raises(ValueError, Polynomial, [1, float("inf")])
    check_raises(ValueError, Polynomial, [1, float("nan")])
    check_raises(ValueError, Polynomial, [1, 1, 1, 1, 1, 1])  # degree 5
    check_raises(TypeError, Polynomial, [1, "2"])
    check_raises(TypeError, Polynomial, [True, 1])


@test
def evaluate_and_print():
    polynomial = Polynomial([5, -1, 0, 2])
    check_equal(polynomial.evaluate(2), 19.0)
    check_equal(str(polynomial), "2x^3 - x + 5")


# --- Known bugs -----------------------------------------------------------

@test
@known_failure("cubic with no x^2 or x term divides 0 by 0", ZeroDivisionError)
def cubic_with_only_a_cube_and_a_constant():
    check_roots([([-1, 0, 0, 1], [1]), ([1, 0, 0, 1], [-1]), ([-8, 0, 0, 1], [2])])


@test
@known_failure("the quartic solver reaches the same cubic bug", ZeroDivisionError)
def quartic_that_reaches_the_cubic_bug():
    check_roots([([1, -1, 0, 0, 1], [])])
