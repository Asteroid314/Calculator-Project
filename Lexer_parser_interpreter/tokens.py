class Token[TType, TValue]:
    def __init__(self, type: TType, value: TValue):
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

    def setValue(self, toSet) -> float:
        if type(toSet) == int or type(toSet) == float:
            self.value = toSet
            return toSet
        else:
            raise TypeError(
                "The type of data you tried to enter was incorrect, please try again."
            )
