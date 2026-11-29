from typing import Any, Generic, TypeVar

T_co = TypeVar("T_co", covariant=True)


class Token(Generic[T_co]):
    def __init__(self, type: str, value: T_co):
        self.type = type
        self.value = value

    def getValue(self):
        return self.value


class Variable:
    def __init__(
        self, character: str, value: float = 0
    ):  # variable values default to 0, just like in a normal calculator
        self.name = character
        self.type = "VAR"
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
