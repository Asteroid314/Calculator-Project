from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from Calculate.complex import Complex

from .constants import *
from .errors import *
from .tokens import *


class Lexer:
    def __init__(self):
        self.expression: list[str] = None
        self.idx = 0
        self.char: str = None
        self.tokens: list[Token[float | int | Complex | str]] = []
        self.variableSetValue = 0

    def SetExpression(self, expr: list[str]):
        if len(expr) == 0:  # empty input
            raise InvalidExpressionError(
                "Expression cannot be empty, please enter something"
            )
        else:
            return expr

    def IncrementCharacter(
        self,
    ) -> bool:  # increments the character along the string of tokens
        self.idx += 1
        if self.idx < len(self.expression):
            self.char = self.expression[self.idx]
            return False
        else:
            return True

    def InterpretOperation(
        self,
    ) -> Token[str]:  # encodes an operation based on its type
        if self.char not in ARITHMETIC_OPERATORS:
            raise MissingTokenError(
                "This character is not in the available syntax"
            )  # should not occur
        else:
            originalChar = self.char
            self.IncrementCharacter()  # causes an incrementation so that the new character is the current
            if originalChar == "+":
                return Token(ParserTokenType.Plus, "+")
            elif originalChar == "-":
                return Token(ParserTokenType.Minus, "-")
            elif originalChar == "/":
                return Token(ParserTokenType.Div, "/")
            elif originalChar == "*":
                return Token(ParserTokenType.Mul, "*")
            elif originalChar == "^":
                return Token(ParserTokenType.Power, "^")
            elif originalChar == "!":
                return Token(ParserTokenType.Fact, "!")
            elif originalChar == "%":
                return Token(ParserTokenType.Mod, "%")
        raise Exception()

    def InterpretBrackets(self) -> Token[str]:
        originalChar = self.char
        if originalChar == "(":
            if self.idx > 0 and (
                self.expression[self.idx - 1] in INTEGERS
                or self.expression[self.idx - 1] == ")"
            ):
                self.tokens.append(Token(ParserTokenType.Mul, "*"))
            self.IncrementCharacter()
            return Token(ParserTokenType.LParen, "(")
        elif originalChar == ")":
            self.IncrementCharacter()
            return Token(ParserTokenType.RParen, ")")
        raise Exception()

    def InterpretFunction(self):
        if self.idx > 0 and len(self.tokens) > 0:
            lastToken = self.tokens[-1]  # useful for finding implicit multpilication
            if lastToken.type == ParserTokenType.Int:  # implicit multiplication
                self.tokens.append(Token(ParserTokenType.Mul, "*"))

        result = ""
        while (self.char in ALPHABET) and (self.idx < len(self.expression)):
            result += self.char
            self.IncrementCharacter()

        # this runs if a successful thing is found

        if result == "sin":
            return Token(ParserTokenType.Function, "SIN")
        elif result == "cos":
            return Token(ParserTokenType.Function, "COS")
        elif result == "tan":
            return Token(ParserTokenType.Function, "TAN")
        elif result == "sqrt":
            return Token(ParserTokenType.Function, "SQRT")
        else:
            raise InvalidExpressionError("Result not in functions")

    def InterpretNumber(self):  # is able to encode integers and floating points
        floating = False
        result = ""
        negative = False

        while self.char == "-":  # effectively just handles grouped negatives e.g 4--4
            negative = not negative
            self.IncrementCharacter()

        while (self.char in INTEGERS or self.char == ".") and (
            self.idx < len(self.expression)
        ):
            if self.char == ".":  # checks for floating point symbol
                if not floating:
                    floating = True
                    result += self.char
                else:
                    raise InvalidExpressionError(
                        "This number has incorrect syntax: two floating points"
                    )  # make more specific errors
            else:
                result += self.char

            self.IncrementCharacter()

        # after this has ran, the current char will be the one after the end of number

        if result:
            if floating and not negative:
                return Token(ParserTokenType.Float, float(result))
            elif floating and negative:
                return Token(ParserTokenType.Float, 0 - float(result))
            elif not floating and not negative:
                return Token(ParserTokenType.Int, int(result))
            elif not floating and negative:
                return Token(ParserTokenType.Int, 0 - int(result))
        elif len(result) == 0 and negative:  # caused by doing something like -(8)
            return Token(ParserTokenType.Negate, -1)
        else:
            return None
        raise MissingTokenError("The expression has been inputted in a malformed way.")

    def InterpretVariable(self):
        currChar = self.char
        if len(self.tokens) > 0 and self.idx > 0:
            lastToken = self.tokens[-1]
            if (
                lastToken.type == ParserTokenType.Int
            ):  # implicit multiplication of a variable
                self.tokens.append(Token(ParserTokenType.Mul, "*"))

        self.IncrementCharacter()
        return Variable(
            currChar, self.variableSetValue
        )  # there is simply no point to check, as all variables have the same type anyways

    def ParseText(self):  # iterates over tokens and checks for incorrect syntaxing
        balancedParenthesisCount = 0

        while self.idx < len(self.expression):

            while self.char in WHITELISTED:
                self.IncrementCharacter()
                if self.idx >= len(self.expression):
                    break

            if (
                self.char in INTEGERS
                or (self.char == "-" and self.idx == 0)
                or (
                    self.char == "-"
                    and self.idx > 0
                    and (self.expression[self.idx - 1] not in INTEGERS)
                    and (self.expression[self.idx - 1] not in VARIABLES)
                    and (self.expression[self.idx - 1] not in BRACKETS)
                )
            ):
                resultantToken = self.InterpretNumber()
                if resultantToken is not None:
                    self.tokens.append(resultantToken)

            if self.char in ARITHMETIC_OPERATORS:
                self.tokens.append(self.InterpretOperation())

            if self.char in ALPHABET:
                self.tokens.append(self.InterpretFunction())

            if self.char in VARIABLES:
                self.tokens.append(self.InterpretVariable())

            if self.char in BRACKETS:
                if self.char == "(":
                    balancedParenthesisCount += 1
                else:
                    balancedParenthesisCount -= 1

                if (
                    balancedParenthesisCount < 0
                ):  # caused by more than one right bracket without a left before it
                    raise InvalidParenthesisError(
                        "The parenthesis are ordered incorrectly."
                    )
                self.tokens.append(self.InterpretBrackets())

            if (
                self.char not in ARITHMETIC_OPERATORS
                and self.char not in INTEGERS
                and self.char not in BRACKETS
                and self.char not in WHITELISTED
                and self.char not in FUNCTIONS
                and self.char not in ALPHABET
                and self.char not in VARIABLES
            ):  # this should not occur, however there will be more debug added later
                raise InvalidExpressionError(
                    f"This character is not in the available syntax: {self.char}"
                )

        # this part of the lexer does simple debugging based on incorrect brackets
        if balancedParenthesisCount != 0:
            raise InvalidParenthesisError("The parenthesis do not cancel out")

        # add an EOL (End of line) token on the end of the lexed token output
        self.tokens.append(Token(ParserTokenType.EOF, "-1"))

        return self.tokens

    def ResetInitialise(
        self, newExpr, newVariableSetVal
    ):  # resets the lexer so that a new line is not affected by a previous one
        self.expression = self.SetExpression(newExpr)
        self.idx = 0
        self.char = self.expression[self.idx]
        self.tokens = []
        self.variableSetValue = newVariableSetVal
