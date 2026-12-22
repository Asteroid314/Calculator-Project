from . import settings
from .errors import InvalidParenthesisError, InvalidExpressionError, EatingTokenError, ParameterError
from ..Equation.errors import MalformationError, UndefinedError

USER_ERRORS = (ValueError, TypeError, ArithmeticError, InvalidParenthesisError, 
               InvalidExpressionError, EatingTokenError, ParameterError, MalformationError, UndefinedError)


def report_error(error, line=None):
    """Print an exception from the main loop. If line (the text that was calculated) is given and the error knows
    where in it the problem is, the line is printed with a ^ under that place.
    With debug mode on (settings.debug), the full traceback is printed as well."""
    text = str(error) or type(error).__name__
    if isinstance(error, RecursionError):
        print("Error: that expression is nested too deeply.")
    elif isinstance(error, USER_ERRORS):
        print(f"Error: {text}")
        position = getattr(error, "position", None)
        if line is not None and position is not None:
            print("  " + line)
            print("  " + "".join(c if c == "\t" else " " for c in line[:position]) + "^")
    else:
        print(f"Internal error ({type(error).__name__}): {text}")
        if not settings.debug:
            print("Turn on debug mode in the settings to see the details.")
    if settings.debug:
        print("Traceback (most recent call last):")
        frames, tb = [], error.__traceback__
        while tb is not None:
            frames.append(tb)
            tb = tb.tb_next
        for tb in frames[-15:]:
            code = tb.tb_frame.f_code
            print(f'  File "{code.co_filename}", line {tb.tb_lineno}, in {code.co_name}')
        print(f"{type(error).__name__}: {text}")
    