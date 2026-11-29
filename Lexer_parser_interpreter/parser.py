from enum import Enum, auto
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from Calculate.complex import Complex
from Calculate.registry import execute

from .errors import *
from .lexer import *

type TokenValueType = float | str | Complex


class Parser:
    def __init__(self):
        self.idx = 0
        self.tokensArray: list[Token[TokenValueType]] = None
        self.token: Token[TokenValueType] = None

    def IncrementCharacter(self):
        self.idx += 1
        if self.token.type != ParserTokenType.EOF:
            self.token = self.tokensArray[self.idx]
            return self.token
        return False

    def EatToken(self, tokenType: ParserTokenType):
        if self.token.type == tokenType:  # therefore it is correct
            self.IncrementCharacter()
        else:
            raise EatingTokenError(
                f"The token type you are inputting does not match the current token type: inputted type {tokenType}, correct type {self.token.type}"
            )

    def Peek(self):  # deprecated
        return self.tokensArray[self.idx + 1]

    def Factor(self) -> Token[TokenValueType]:
        curr_token = self.token
        if curr_token.type == ParserTokenType.Int:
            self.EatToken(ParserTokenType.Int)

        elif curr_token.type == ParserTokenType.Float:
            self.EatToken(ParserTokenType.Float)

        elif curr_token.type == ParserTokenType.Function:
            self.EatToken(ParserTokenType.Function)

        elif curr_token.type == ParserTokenType.Variable:
            self.EatToken(ParserTokenType.Variable)

        elif (
            curr_token.type == ParserTokenType.Negate
            or curr_token.type == ParserTokenType.LParen
        ):  # one of two possibilities, -() or ()
            negative = False

            if curr_token.type == ParserTokenType.Negate:
                negative = True
                self.EatToken(ParserTokenType.Negate)

            # if curr_token.type == ParserTokenType.Int:
            #     self.EatToken(ParserTokenType.Int)

            # elif curr_token.type == ParserTokenType.Float:
            #     self.EatToken(ParserTokenType.Float)

            # there is a more efficient way to do this, but ultimately I can't be bothered to implement it.

            self.EatToken(ParserTokenType.LParen)
            result = self.AddSub()
            if negative:
                result.value = 0 - result.value  # negating the value

            self.EatToken(ParserTokenType.RParen)

            return result
        else:
            raise InvalidExpressionError(
                "The expression is invalid at index: ", self.idx, curr_token.type
            )

        return curr_token

    def FunctionsParsing(self):
        leftToken = self.Factor()

        if leftToken.type == ParserTokenType.Function:

            if (
                self.token.type != ParserTokenType.LParen
            ):  # all of these functions NEED a left parenthesis after the function, so should error if this is not met.
                raise InvalidExpressionError(
                    "There are no brackets after the function!"
                )
            toBePassed = self.Factor()  # as there will be a bracketed expression in it

            if leftToken.value == "SIN":
                toBePassed.value = execute(
                    "sine", execute("degtorad", toBePassed.value)
                )
            elif leftToken.value == "COS":
                toBePassed.value = execute(
                    "cosine", execute("degtorad", toBePassed.value)
                )
            elif leftToken.value == "TAN":
                toBePassed.value = execute(
                    "tangent", execute("degtorad", toBePassed.value)
                )
            elif leftToken.value == "SQRT":
                toBePassed.value = execute("sqrt", toBePassed.value)

            return toBePassed
        return leftToken

    def Power(self):
        leftToken = self.FunctionsParsing()

        if (
            self.token.type == ParserTokenType.Fact
            and leftToken.type == ParserTokenType.Int
        ):
            leftToken.value = execute("factorial", leftToken.value)
            self.EatToken(ParserTokenType.Fact)

        if self.token.type == ParserTokenType.Power:
            self.EatToken(ParserTokenType.Power)

            leftToken.value = execute("power", leftToken.value, self.Power().value)

        return leftToken

    def MulDiv(self):
        leftToken = self.Power()

        while (
            self.token.type == ParserTokenType.Mul
            or self.token.type == ParserTokenType.Div
            or self.token.type == ParserTokenType.Mod
        ):
            currentToken = self.token

            if currentToken.type == ParserTokenType.Mul:
                self.EatToken(ParserTokenType.Mul)
                leftToken.value = execute(
                    "multiply", leftToken.value, self.Power().value
                )

            elif currentToken.type == ParserTokenType.Div:
                self.EatToken(ParserTokenType.Div)
                leftToken.value = execute("divide", leftToken.value, self.Power().value)

            elif currentToken.type == ParserTokenType.Mod:
                self.EatToken(ParserTokenType.Mod)
                leftToken.value = execute(
                    "modulus", leftToken.value, self.Power().value
                )

        return leftToken

    def AddSub(self):
        leftToken = self.MulDiv()

        while (
            self.token.type == ParserTokenType.Plus
            or self.token.type == ParserTokenType.Minus
        ):
            currentToken = self.token

            if currentToken.type == ParserTokenType.Plus:
                self.EatToken(ParserTokenType.Plus)
                leftToken.value = execute("add", leftToken.value, self.MulDiv().value)

            elif currentToken.type == ParserTokenType.Minus:
                self.EatToken(ParserTokenType.Minus)
                leftToken.value = execute(
                    "subtract", leftToken.value, self.MulDiv().value
                )

        return leftToken

    def ResetParser(self, newTokensArray: list[Token[TokenValueType]]):
        self.idx = 0
        self.tokensArray = newTokensArray
        self.token = self.tokensArray[self.idx]
