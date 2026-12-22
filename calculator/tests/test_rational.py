"""Exact arithmetic, and the solvers that use it."""
from ..Calculate.rational import Rational
from ..Equation.errors import InfiniteSolutionsError, NoSolutionError
from ..Equation.polynomial import Polynomial
from ..Equation.simultaneous_solver import LinearSystem
from ..Lexer_parser_interpreter import display, settings

from .framework import test, check, check_equal, check_raises


def exact_rows(*equations):
    """Rows of Rationals from strings such as "0.1 0.2 0.3"."""
    return [[Rational.parse(token) for token in equation.split()] for equation in equations]


def shown(value, number_format="auto", places=6):
    """display.format_number under the given settings, which are then restored."""
    saved = settings.number_format, settings.decimal_places
    settings.number_format, settings.decimal_places = number_format, places
    try:
        return display.format_number(value)
    finally:
        settings.number_format, settings.decimal_places = saved


@test
def parsing():
    cases = [("3", 3, 1), ("-0.1", -1, 10), (".5", 1, 2), ("5.", 5, 1), ("+2.50", 5, 2),
             ("1e-3", 1, 1000), ("1.5E+2", 150, 1), ("1/3", 1, 3), ("-2/6", -1, 3)]
    for text, numerator, denominator in cases:
        check_equal(Rational.parse(text).as_integer_ratio(), (numerator, denominator))


@test
def rejected_text():
    for text in ("", "-", ".", "a", "inf", "nan", "1.2.3", "1e", "e5", "1/0", "1/-3",
                 "0.5/2", "1_000", "--1", "1e401", "1e999999999"):
        check_raises(ValueError, Rational.parse, text)


@test
def arithmetic_and_comparison():
    third, sixth = Rational(1, 3), Rational(1, 6)
    check_equal(third + sixth, Rational(1, 2))
    check_equal(third - sixth, sixth)
    check_equal(third * 3, 1)
    check_equal(1 / third, 3)
    check_equal(third / sixth, 2)
    check_equal(Rational(2, -4).as_integer_ratio(), (-1, 2))
    check(third < 0.5 and third > 0 and Rational(1, 2) == 0.5, "comparison")
    check(Rational(1, 10) != 0.1, "the float 0.1 is not exactly one tenth")
    check_equal(hash(Rational(1, 2)), hash(0.5))
    check_raises(ZeroDivisionError, Rational, 1, 0)


@test
def rounding_is_exact():
    check_equal(format(Rational(2, 3), ".4f"), "0.6667")
    check_equal(format(Rational(1, 8), ".2f"), "0.12")          # tie goes to even
    check_equal(format(Rational(-5, 2), ".0f"), "-2")
    check_equal(format(Rational(2, 3), ".3e"), "6.667e-01")
    check_equal(format(Rational(99999, 1), ".2e"), "1.00e+05")  # carry
    check_equal(format(Rational(0), ".2e"), "0.00e+00")
    check_equal(format(Rational.parse("123456789.123456789"), ".9f"), "123456789.123456789")


@test
def exact_systems():
    solution = LinearSystem(exact_rows("3 0 1", "0 1 0.5")).solve()
    check_equal(solution, [Rational(1, 3), Rational(1, 2)])
    # Rows whose largest denominator is not a common multiple of the others
    check_equal(LinearSystem(exact_rows("1/6 1/4 5/12", "1 -1 0")).solve(), [1, 1])
    check_raises(InfiniteSolutionsError,
                 LinearSystem(exact_rows("0.1 0.2 0.3", "0.3 0.6 0.9")).solve)
    check_raises(NoSolutionError, LinearSystem(exact_rows("1/3 1 1", "1 3 4")).solve)
    check_raises(OverflowError, LinearSystem(exact_rows("1e-300 1e300")).solve)


@test
def solution_display():
    check_equal(shown(Rational(1, 3)), "1/3 (0.3333333333333333)")
    check_equal(shown(Rational(1, 3), "fixed", 4), "0.3333")
    check_equal(shown(Rational(1, 3), "scientific", 2), "3.33e-01")
    check_equal(shown(Rational(2), "fixed"), "2")
    check_equal(shown(Rational(-1, 10 ** 9), "fixed"), "0.000000")
    check_equal(shown([Rational(1, 2)]), "[1/2 (0.5)]")
    check_equal(shown(Rational(1, 10 ** 400)).split()[1], "(1.0000000000000000e-400)")


@test
def exact_polynomials():
    check_equal(Polynomial([Rational(-1), Rational(3)]).solve(), [Rational(1, 3)])
    polynomial = Polynomial([Rational.parse(t) for t in "1/3 -0.5 1/7".split()])
    check_equal(str(polynomial), "(1/7)x^2 - 0.5x + 1/3")
    check_raises(ValueError, Polynomial, [Rational(1), Rational.parse("1e-400")])
    