class Token:
    position = None #index in the typed line where this token starts (set by the lexer)
    
    def __init__(self, type, value):
        self.type = type
        self.value = value

    def getValue(self):
        return self.value
    
class ComplexToken: #a token which has a list of arguments comma seperated
    def __init__(self, type=None): #value is set afterwards
        self.type = type
        self.valueArray = []
        
    def PushArgumentToStack(self, argument):
        self.valueArray.append(argument)
        return self.valueArray
    
    def AccessIndex(self, index):
        if not 0 <= index < len(self.valueArray):
            raise ValueError("The index that you typed in is not a valid one and was out of range.")
        else:
            return self.valueArray[index].value
        
    def ReturnArrayLen(self):
        return len(self.valueArray)
    
    def getValueArray(self):
        return self.valueArray

class Variable:
    def __init__(self, character, value=0): #variable values default to 0, just like in a normal calculator
        self.name = character
        self.type = 'VAR'
        self.value = self.setValue(value)

    def getValue(self):
        return self.value

    def setValue(self, toSet):
        if type(toSet) == int or type(toSet) == float:
            self.value = toSet
            return toSet
        else:
            raise TypeError("The type of data you tried to enter was incorrect, please try again.")
