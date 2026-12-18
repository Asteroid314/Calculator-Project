class InvalidParenthesisError(Exception):
    """At least one parenthesis has not been balanced."""
    pass

class InvalidExpressionError(Exception):
    """The input expression cannot be tokenised appropriately."""
    pass

class EatingTokenError(Exception):
    """Token being eaten is invalid."""
    pass

class ParameterError(Exception):
    """The parameters to a function are either missing or wrong"""