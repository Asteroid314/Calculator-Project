from .errors import *
from .lexer import *
from ..Calculate.registry import REGISTRY
from ..Calculate.complex import Complex

MULTI_ARGUMENT = {'HCF': 'HCF', 'LCM': 'LCM'}

#the registry operation used instead when a value is complex
COMPLEX_OPERATIONS = {'PLUS': 'complex_add', 'MINUS': 'complex_subtract', 'MUL': 'complex_multiply', 
                      'DIV': 'complex_divide', 'POWER': 'complex_power'}
OPERATOR_SYMBOLS = {'MOD': '%', 'DIVINT': '//', 'CHOOSE': 'C', 'PERM': 'P'}
COMPLEX_FUNCTIONS = {'CONJ': 'complex_conjugate', 'RE': 'complex_real', 'IM': 'complex_imaginary', 'ABS': 'complex_absolute'}

def Negate(value):
    '''Minus the value, which may be complex.'''
    if isinstance(value, Complex):
        return Complex(0 - value.Re, 0 - value.Im)
    return 0 - value

class Parser:
    def __init__(self):
        self.idx = 0
        self.tokensArray = None
        self.tokensArrayReplica = None
        self.token = None
        self.angleUnit = 'degree'
        self.randomGenerator = None
        self.generator = None
        self.complexMode = False
        self.assigmentCount = 0

    def IncrementCharacter(self):
        '''Increments the index and corresponding character'''
        self.idx += 1
        if self.token.type != 'EOL':
            self.token = self.tokensArray[self.idx]
            return self.token
        return False

    def EatToken(self, tokenType):
        '''A validation method to make sure that the current token is the one being fed into EatToken.'''
        if self.token.type == tokenType: #therefore it is correct
            self.IncrementCharacter()
        else:
            raise EatingTokenError(f"The token type you are inputting does not match the current token type: inputted type {tokenType}, correct type {self.token.type}", self.token.position)

    @staticmethod
    def Operate(name, left, right):
        '''Runs a registry operation on two values, using the complex version if either value is complex.'''
        if isinstance(left, Complex) or isinstance(right, Complex):
            if name not in COMPLEX_OPERATIONS:
                raise ValueError(f"the {OPERATOR_SYMBOLS[name]} operator does not support complex numbers")
            name = COMPLEX_OPERATIONS[name]
        return REGISTRY.execute(name, left, right)

    @staticmethod
    def DecideRes(var, wantsTokens): 
        '''Takes in a value and returns the correct token. This is useful for later processing as integers may be considered floating point
        causing them to break'''
        if type(var) != int and type(var) != float:
            raise TypeError("Wrong variable value type.")
        else:
            if not var % 1:
                if wantsTokens:
                    return Token("INT", var)
                else:
                    return int(var)
            else:
                if wantsTokens:
                    return Token("FLT", var)
                else:
                    return float(var)
        
    def Factor(self):
        curr_token = self.token
        negative = False
        
        if curr_token.type in ('INT', 'FLT', 'FUNCTION', 'NEGATE'):
            self.EatToken(curr_token.type)
            
        elif curr_token.type == 'VAR':
            self.EatToken("VAR")
            return self.DecideRes(curr_token.value, True)
            
        elif curr_token.type == 'IMAG':
            self.EatToken("IMAG")
            return Token('CPX', Complex(0, 1))
            
        elif curr_token.type != 'LPAREN':
            if curr_token.type == 'EOL':
                raise InvalidExpressionError("The expression ends unexpectedly", curr_token.position)
            raise InvalidExpressionError("The expression is invalid here", curr_token.position)
        
        if (self.token.type == 'LPAREN' and curr_token.type == 'NEGATE' or curr_token.type == 'LPAREN'): #one of two possibilities, -() or ()
            if curr_token.type == 'NEGATE':
                negative = True
            multiArguments = False
                
            self.EatToken('LPAREN')
            
            result = self.AddSub()
            if negative:
                result.value = Negate(result.value) #negating the value
            
            complexT = ComplexToken()
            complexT.PushArgumentToStack(result)
            
            while self.token.type == 'COMMA':
                multiArguments = True
                
                self.EatToken('COMMA')
                result = self.AddSub()
                complexT.PushArgumentToStack(result)
                
            if self.token.type == 'RPAREN':
                self.EatToken('RPAREN')
                if not multiArguments:
                    return result
                else:
                    return complexT 
        return curr_token

    def PeekAhead(self):
        if self.idx + 1 < len(self.tokensArray):
            return self.tokensArray[self.idx + 1]
        else:
            raise InvalidExpressionError("Your expression is invalid as you are using peekahead on an EOF token.")
    
    def FunctionsParsing(self):
        '''Handles all function parsing. Will be optimized later'''
        
        negative = False
        leftToken = self.Factor()
        if isinstance(leftToken, ComplexToken): #a bracket holding commas, with no function in front of it
            raise ParameterError("Values separated by commas must come after a function, for example c(5, 2)")
        
        if leftToken.type == 'NEGATE' and self.token.type == 'FUNCTION': #we are checking for a negate token before a function, which just negates the output val
            negative = True
            leftToken = self.Factor()
        
        if leftToken.type == 'FUNCTION':
            if self.token.type != 'LPAREN': #no valid case where left parenthesis is not after function name
                raise InvalidExpressionError("There are no brackets after the function!", self.token.position)
            toBePassed = self.Factor() #since the bracketed expression is in the function call
            
            if isinstance(toBePassed, Token):
                if isinstance(toBePassed.value, Complex):
                    if leftToken.value not in COMPLEX_FUNCTIONS:
                        raise ParameterError(f"{leftToken.value.lower()} does not support complex numbers", leftToken.position)
                    toBePassed.value = REGISTRY.execute(COMPLEX_FUNCTIONS[leftToken.value], toBePassed.value)
                elif leftToken.value in ('CONJ', 'RE', 'IM'): #these also accept real numbers
                    toBePassed.value = REGISTRY.execute(COMPLEX_FUNCTIONS[leftToken.value], toBePassed.value)

                elif leftToken.value in ('SIN', 'COS', 'TAN', 'ARCSINE', 'ABS', 'CEIL', 'FLOOR', 'CBRT', 'LOG'):
                    toBePassed.value = REGISTRY.execute(leftToken.value, toBePassed.value)

                elif leftToken.value == 'LN': #the natural log is LOG with one argument
                    toBePassed.value = REGISTRY.execute("LOG", toBePassed.value)

                elif leftToken.value == 'SQRT':
                    if self.complexMode and toBePassed.value < 0: #only in complex mode
                        toBePassed.value = REGISTRY.execute("complex_sqrt_negative", toBePassed.value)
                    else:
                        toBePassed.value = REGISTRY.execute("SQRT", toBePassed.value)

                elif leftToken.value in MULTI_ARGUMENT:
                    toBePassed.value = REGISTRY.execute(MULTI_ARGUMENT[leftToken.value], toBePassed.value)

                elif leftToken.value == 'RANDOM': #random wihout setting the seed, just a maximum value
                    toBePassed.value = REGISTRY.execute("OUTPUT_RANDOM", toBePassed.value, self.generator)

            elif isinstance(toBePassed, ComplexToken): #these tokens have multiple arguments and must be processed differently
                if any(isinstance(v.value, Complex) for v in toBePassed.getValueArray()):
                    raise ParameterError(f"{leftToken.value.lower()} does not support complex numbers", leftToken.position)
                name = leftToken.value if leftToken.value == 'LOG' else MULTI_ARGUMENT.get(leftToken.value)
                if name is None:
                    raise ParameterError(f"{leftToken.value.lower()} takes one argument", leftToken.position)
                toBePassed = self.DecideRes(REGISTRY.execute(name, *[v.value for v in toBePassed.getValueArray()]), True)
                
            if negative:
                toBePassed.value = Negate(toBePassed.value)
            return toBePassed
        
        return leftToken

    def Parse(self):
        '''Parses a whole line.'''
        result = self.AddSub()
        if self.token.type != 'EOL':
            raise InvalidExpressionError("Unexpected input after a complete expression", self.token.position)
        return result

    def Power(self):
        if self.token.type == 'NEGATE':
            self.EatToken('NEGATE')
            result = self.Power()
            result.value = Negate(result.value)
            return result
        leftToken = self.FunctionsParsing()
        
        if self.token.type == 'FACT' and isinstance(leftToken.value, Complex):
            raise ParameterError("factorial does not support complex numbers", self.token.position)
        if self.token.type == 'FACT' and leftToken.type == 'INT':
            leftToken.value = REGISTRY.execute("FACT", leftToken.value)
            self.EatToken('FACT')


        if self.token.type == 'POWER':
            self.EatToken('POWER')

            leftToken.value = self.Operate("POWER", leftToken.value, self.Power().value)
            
        return leftToken

    def MulDiv(self):
        leftToken = self.Power()

        while self.token.type in ('MUL', 'DIV', 'MOD', 'DIVINT', 'CHOOSE', 'PERM'):
            currentToken = self.token
            self.EatToken(currentToken.type)
            leftToken.value = self.Operate(currentToken.type, leftToken.value, self.Power().value)

        return leftToken

    def AddSub(self):
        leftToken = self.MulDiv()

        while self.token.type in ('PLUS', 'MINUS', 'ASSIGN'):
            currentToken = self.token

            if currentToken.type == 'PLUS':
                self.EatToken('PLUS')
                leftToken.value = self.Operate("PLUS", leftToken.value, self.MulDiv().value)

            elif currentToken.type == 'MINUS':
                self.EatToken('MINUS')
                leftToken.value = self.Operate("MINUS", leftToken.value, self.MulDiv().value)

            elif currentToken.type == 'ASSIGN':                #this is more complex as we have to consider both sides.
                nextToken = self.PeekAhead()
                if (nextToken.type == 'VAR' or self.tokensArrayReplica[self.idx - 1].type == 'VAR') and self.assigmentCount == 0:
                    self.assigmentCount += 1
                    if self.tokensArrayReplica[self.idx - 1].type == 'VAR' and hasattr(self.tokensArrayReplica[self.idx - 1], 'variableName') \
                        or (nextToken.type == 'VAR' and self.tokensArrayReplica[self.idx - 1].type == 'VAR'):
                        variableObject = self.tokensArrayReplica[self.idx - 1]
                        self.IncrementCharacter()
                        valueToUse = self.AddSub()
                        variableObject.SetNewValue(valueToUse.value)
                        return valueToUse
                        
                    elif nextToken.type == 'VAR' and hasattr(nextToken, 'variableName'):
                        self.PeekAhead().SetNewValue(leftToken.value)
                        self.token.type = 'EOL' #stops the parser from erroring despite the fact program has already ended
                        return leftToken        
                else:
                    raise InvalidExpressionError("Your variable assignment expression was invalid. Variables must be assigned X = ... or ... = X.")
        return leftToken

    def ResetParser(self, newTokensArray, newAngleUnit, generatorObject, complexMode=False):
        '''Resets the parser. Useful for when a parser object is used several times.'''
        self.idx = 0
        self.assigmentCount = 0
        self.tokensArray : list = newTokensArray
        self.tokensArrayReplica : list = self.tokensArray.copy()
        self.token : Token = self.tokensArray[self.idx]
        self.angleUnit : str = newAngleUnit
        self.generator = generatorObject
        self.complexMode = complexMode