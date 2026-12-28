"""Lexer and parser: what normal calculation does."""
from ..Calculate.complex import Complex
from ..Calculate.registry import REGISTRY
from ..Lexer_parser_interpreter import settings
from ..Lexer_parser_interpreter.constants import VARIABLES
from ..Lexer_parser_interpreter.errors import InvalidExpressionError, InvalidParenthesisError, ParameterError
from ..Lexer_parser_interpreter.lexer import Lexer
from ..Lexer_parser_interpreter.parser import Parser

from .framework import test, check, check_equal, check_close, check_raises


def calculate(text, angle_unit="degree", complex_mode=False):
    """The value of one typed line, calculated the same way the terminal does it."""
    saved_unit = settings.angle_unit
    settings.angle_unit = angle_unit # the trig functions read the setting directly
    try:
        lexer = Lexer()
        lexer.ResetInitialise(text, complex_mode)
        parser = Parser()
        parser.ResetParser(lexer.ParseText(), angle_unit,
                           REGISTRY.execute("NEW_GENERATION"), complex_mode)
        return parser.Parse().value
    finally:
        settings.angle_unit = saved_unit


def check_all(cases):
    """Check a list of (typed line, expected value) pairs."""
    for text, expected in cases:
        try:
            check_close(calculate(text), expected)
        except Exception as error:
            # Re-raise with the failing input, keeping the original error type.
            raise type(error)(f"{text!r}: {error}")


@test
def four_operations_and_precedence():
    check_all([("1+2", 3), ("10-4-3", 3), ("5 - 1", 4), ("2+3*4", 14),
               ("8/2/2", 2), ("2*(3+4)", 14), ("1.5+2.25", 3.75), ("1.5-1", 0.5)])


@test
def powers():
    check_all([("2^10", 1024), ("2^3^2", 512), ("-2^2", -4), ("(-2)^2", 4), ("2^-1", 0.5)])


@test
def negative_numbers():
    check_all([("-5", -5), ("4--4", 8), ("2*-3", -6), ("-(3)", -3), ("-sin(30)", -0.5)])


@test
def remainder_and_whole_division():
    check_all([("7//2", 3), ("7%3", 1), ("7//-2", -4), ("1//0.1", 9)])


@test
def implicit_multiplication_before_brackets_and_functions():
    check_all([("2(3+1)", 8), ("(2)(3)", 6), ("2.5(2)", 5), ("2sin(30)", 1)])


@test
def functions():
    check_all([("sqrt(16)", 4), ("sqrt(2)", 1.4142135623730951), ("cbrt(27)", 3),
               ("cbrt(-8)", -2), ("abs(-3)", 3), ("floor(-2.5)", -3), ("ceil(2.1)", 3),
               ("ln(1)", 0), ("log(2,8)", 3), ("5!", 120), ("5C2", 10),
               ("5P2", 20), ("hcf(12,18)", 6), ("lcm(4,6)", 12)])


@test
def random_stays_in_range():
    for _ in range(50):
        check(0 <= calculate("random(6)") <= 5, "random(6) left the range 0 to 5")


@test
def angle_units():
    check_close(calculate("sin(30)"), 0.5)
    check_close(calculate("cos(180)"), -1)
    check_close(calculate("arcsine(1)"), 90)
    check_close(calculate("sin(1.5707963267948966)", "radian"), 1)
    check_close(calculate("sin(100)", "gradian"), 1)


@test
def mistakes_raise_the_right_errors():
    check_raises(InvalidExpressionError, calculate, "")
    check_raises(InvalidExpressionError, calculate, "2+")
    check_raises(InvalidExpressionError, calculate, "foo(2)")
    check_raises(InvalidExpressionError, calculate, "1.2.3")
    check_raises(InvalidExpressionError, calculate, "1 2")
    check_raises(InvalidParenthesisError, calculate, "(1+2")
    check_raises(InvalidParenthesisError, calculate, "1+2)")
    check_raises(ParameterError, calculate, "(1,2)")
    check_raises(ValueError, calculate, "1/0")
    check_raises(ValueError, calculate, "sqrt(-1)")
    check_raises(ValueError, calculate, "tan(90)")


@test
def complex_square_root_of_a_negatrive():
    result = calculate("sqrt(-4)", complex_mode=True)
    check(isinstance(result, Complex), "expected a complex number")
    check_close(result.Re, 0)
    check_close(result.Im, 2)


# --- Regression tests -----------------------------------------------------


@test
def subtract_after_a_decimal():
    check_all([("1.5 - 1", 0.5), ("2.5 -1", 1.5)])


@test
def subtract_after_a_factorial():
    check_all([("3!-1", 5)])


@test
def lowest_common_multiple_of_three_numbers():
    check_all([("lcm(2,3,4)", 12), ("lcm(2,4,8)", 8)])


@test
def whole_division_of_a_negative():
    check_all([("-7//2", -4)])


@test
def imaginary_unit():
    check_close(calculate("i^2", complex_mode=True), -1)


@test
def arithmetic_on_a_complex_result():
    result = calculate("sqrt(-4)+1", complex_mode=True)
    check_close(result.Re, 1)
    check_close(result.Im, 2)


@test
def implicit_multiplication_between_values():
    check_all([("2 (3)", 6), ("3!(2)", 12), ("(2) sin(30)", 1)])
    check_close(calculate("3i^2", complex_mode=True), -3)


@test
def complex_operators_and_functions():
    for text, real, imaginary in [("1+i", 1, 1), ("2i", 0, 2), ("i-1", -1, 1), ("-i", 0, -1),
                                  ("(1+i)/(1-i)", 0, 1), ("(1+i)*(2)", 2, 2), ("conj(1+i)", 1, -1)]:
        result = calculate(text, complex_mode=True)
        check_close([result.Re, result.Im], [real, imaginary])
    check_close(calculate("abs(3+4i)", complex_mode=True), 5)
    check_raises(ValueError, calculate, "(1+i)%2", "degree", True)


@test
def names_that_are_not_supported():
    check_raises(InvalidExpressionError, calculate, "i")  # only in complex mode
    check_raises(InvalidExpressionError, calculate, "Y")
    check_raises(InvalidExpressionError, calculate, "Z+1")


@test
def lowest_common_multiple_edge_cases():
    check_all([("lcm(7)", 7), ("lcm(-4)", 0), ("lcm(4.0,6)", 12), ("lcm(0,5)", 0), ("lcm(101,103,107)", 1113121)])
    check_raises(ValueError, calculate, "lcm(2.5,5)")
    check_raises(ValueError, calculate, "lcm(2.5)")


@test
def a_minus_at_the_end_is_an_error():
    # Each input must raise an error rather than loop forever.
    for text in ["-", "2+-", "5*-", "!-"]:
        check_raises(InvalidExpressionError, calculate, text)


@test
def constants():
    check_all([("pi", 3.141592653589793), ("2pi", 6.283185307179586), ("e^1", 2.718281828459045),
               ("2.5pi", 7.853981633974483), ("(2)pi", 6.283185307179586)])


@test
def variable_assignment():
    saved = dict(VARIABLES)
    try:
        calculate("X=5")
        check_close(calculate("X+1"), 6)
        calculate("7=X")
        check_close(calculate("2X"), 14)
    finally:
        VARIABLES.update(saved)


@test
def variable_rejects_values_it_cannot_hold():
    saved = dict(VARIABLES)
    try:
        check_raises(TypeError, calculate, "X=i", "degree", True)
        check_raises(TypeError, calculate, "X=10^400")
        check_equal(VARIABLES, saved)
    finally:
        VARIABLES.update(saved)


@test
def complex_numbers_reject_whole_number_operators():
    for text in ("(1+i)//2", "(1+i)C2", "(1+i)P2"):
        check_raises(ValueError, calculate, text, "degree", True)
