"""SolveN: equations written in X."""
from ..Equation.errors import MalformationError, UndefinedError
from ..Equation.solveN import SolveN
from ..Lexer_parser_interpreter.errors import InvalidExpressionError

from .framework import test, known_failure, check_equal, check_close, check_raises


def solve(equation):
    """The roots SolveN finds, using degrees and 3 decimal places like the menu."""
    return SolveN(equation, "degree", None, 3).SolveN()


def check_solutions(cases, tolerance=1e-3):
    """Check a list of (equation, expected roots) pairs."""
    for equation, expected in cases:
        try:
            check_close(solve(equation), expected, tolerance)
        except Exception as error:
            raise type(error)(f"{equation!r}: {error}")


@test
def polynomial_equations():
    check_solutions([("X^2-4=0", [-2, 2]), ("X^2-2=0", [-1.414, 1.414]),
                     ("X^3=X", [-1, 0, 1]), ("X^2+1=0", []), ("2X=5", [2.5])])


@test
def variable_on_both_sides_and_other_functions():
    check_solutions([("3X+1=X+5", [2]), ("2^X=1000000", [19.932])])


@test
def invalid_equations():
    check_raises(MalformationError, solve, "X+1")
    check_raises(MalformationError, solve, "X=1=2")
    check_raises(MalformationError, solve, "1=2")
    check_raises(UndefinedError, solve, "X=")


# --- Known bugs -----------------------------------------------------------

@test
@known_failure("anything after the first complete expression is ignored")
def whole_side_is_used():
    check_solutions([("X(X-1)=2", [-1, 2]), ("2 (X)=4", [2]), ("2.5X=5", [2])])


@test
@known_failure("'-' after a factorial is read as a negative number")
def subtract_after_a_factorial():
    check_solutions([("3!-1=X", [5])])


@test
@known_failure("a root where the curve only touches zero is missed")
def touching_root():
    check_solutions([("(X-0.5)^2=0", [0.5])])


@test
@known_failure("two roots closer together than the step of 1 are missed")
def close_roots():
    check_solutions([("(X-0.2)(X-0.7)=0", [0.2, 0.7])])


@test
# Planning to add ability to input search range
@known_failure("the search stops at -1000 and 1000")
def root_outside_the_search_range():
    check_solutions([("X-5000=0", [5000])])


@test
@known_failure("results are rounded to 3 decimal places")
def small_root():
    check_solutions([("X=0.0001", [0.0001])], 1e-9)


@test
@known_failure("the search does not skip points where the function is undefined", ValueError)
def limited_domain():
    check_solutions([("sqrt(X)=2", [4]), ("ln(X)=1", [2.718]), ("1/X=1", [1])])


@test
@known_failure("Y is treated as another name for X")
def y_is_not_x():
    # Planning to first reject Y then make it a second unknown
    check_raises((MalformationError, InvalidExpressionError), solve, "X+1=Y")
