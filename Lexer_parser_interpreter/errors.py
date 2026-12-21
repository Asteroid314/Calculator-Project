class _PositionedError(Exception):
    """An error that can point at a character of the typed line (position is its index, or None)."""
    def __init__(self, message="", position=None):
        super().__init__(message)
        self.position = position

class InvalidParenthesisError(_PositionedError):
    """At least one parenthesis has not been balanced."""
    pass

class InvalidExpressionError(_PositionedError):
    """The input expression cannot be tokenised appropriately."""
    pass

class EatingTokenError(_PositionedError):
    """Token being eaten is invalid."""
    pass

class ParameterError(_PositionedError):
    """The parameters to a function are either missing or wrong"""
    pass