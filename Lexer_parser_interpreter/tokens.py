from enum import Enum, auto
from typing import Any, Generic, TypeVar

T_co = TypeVar("T_co", covariant=True)


class ParserTokenType(Enum):
    EOF = auto()
    Int = auto()
    Float = auto()
    Function = auto()
    Variable = auto()
    Negate = auto()
    LParen = auto()
    RParen = auto()
    Fact = auto()
    Power = auto()
    Mul = auto()
    Div = auto()
    Plus = auto()
    Minus = auto()
    Mod = auto()


class Token(Generic[T_co]):
    def __init__(self, type: ParserTokenType, value: T_co):
        self.type = type
        self.value = value

    def getValue(self):
        return self.value


class Variable(Token[float]):
    def __init__(
        self, character: str, value: float = 0
    ):  # variable values default to 0, just like in a normal calculator
        self.name = character
        self.type = ParserTokenType.Variable
        self.value = self.setValue(value)

    def getValue(self):
        return self.value

    def setValue(self, toSet: Any) -> float:
        if type(toSet) == int or type(toSet) == float:
            self.value = toSet
            return toSet
        else:
            raise TypeError(
                "The type of data you tried to enter was incorrect, please try again."
            )
