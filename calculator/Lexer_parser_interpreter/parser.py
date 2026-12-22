from .errors import *
from .lexer import *
from ..Calculate.registry import REGISTRY
from ..Calculate.complex import Complex

MULTI_ARGUMENT = {'CHOOSE': 'choose', 'PERM': 'permutation', 'HCF': 'hcf', 'LCM': 'lcm'}

#the registry operation used instead when a value is complex
COMPLEX_OPERATIONS = {'add': 'complex_add', 'subtract': 'complex_subtract', 'multiply': 'complex_multiply', 
                      'divide': 'complex_divide', 'power': 'complex_power'}
OPERATOR_SYMBOLS = {'modulus': '%', 'int_divide': '//'}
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
        self.token = None
        self.angleUnit = 'degree'
        self.randomGenerator = None
        self.generator = None
        self.variableVal = None
        self.complexMode = False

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

    def Operate(self, name, left, right):
        '''Runs a registry operation on two values, using the complex version if either value is complex.'''
        if isinstance(left, Complex) or isinstance(right, Complex):
            if name not in COMPLEX_OPERATIONS:
                raise ValueError(f"the {OPERATOR_SYMBOLS[name]} operator does not support complex numbers")
            name = COMPLEX_OPERATIONS[name]
        return REGISTRY.execute(name, left, right)

    def DecideRes(self, var): 
        '''Takes in a value and returns the correct token. This is useful for later processing as integers may be considered floating point
        causing them to break'''
        if not var % 1:
            return Token("INT", var)
        else:
            return Token("FLT", var)
        
    def DecideAngleUnit(self, func : str, functionOutputType : str,  *operands) -> int:
        '''Simplifies the process of calling a function like sin since you do not have to check the angle unit for every single function call that requires it.
        Function input type is a variable asking for the angle unit that the function requires to operate properly.'''
        if (not func) or (not functionOutputType):
            raise ParameterError("The parameters are missing.")
        
        if self.angleUnit == functionOutputType:
            return REGISTRY.execute(func, *operands)
        else:
            return REGISTRY.execute(UNIT_CONVERSIONS[(self.angleUnit, functionOutputType)], REGISTRY.execute(func, *operands))
        
    def Factor(self):
        curr_token = self.token
        negative = False
        
        if curr_token.type == 'INT':
            self.EatToken('INT')
                
        elif curr_token.type == 'FLT':
            self.EatToken('FLT')
            
        elif curr_token.type == 'FUNCTION':
            self.EatToken('FUNCTION')
            
        elif curr_token.type == 'VAR':
            self.EatToken("VAR")
            return self.DecideRes(self.variableVal)
            
        elif curr_token.type == 'IMAG':
            self.EatToken("IMAG")
            return Token('CPX', Complex(0, 1))
        
        elif curr_token.type == 'NEGATE':
            self.EatToken("NEGATE")
            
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
    
    def FunctionsParsing(self):
        '''Handles all function parsing. Will be optimized later'''
        
        negative = False
        leftToken = self.Factor()
        if isinstance(leftToken, ComplexToken): #a bracket holding commas, with no function in front of it
            raise ParameterError("values separated by commas must come after a function, for example c(5, 2)")
        
        if leftToken.type == 'NEGATE' and self.token.type == 'FUNCTION': #we are checking for a negate token before a function, which just negates the output val
            negative = True
            leftToken = self.Factor()
        
        if leftToken.type == 'FUNCTION':
            if self.token.type != 'LPAREN': #all of these functions NEED a left parenthesis after the function, so should error if this is not met.
                raise InvalidExpressionError("There are no brackets after the function!", self.token.position)
            toBePassed = self.Factor() #as there will be a bracketed expression in it
            
            if isinstance(toBePassed, Token): #this must be optimized later
                if isinstance(toBePassed.value, Complex):
                    if leftToken.value not in COMPLEX_FUNCTIONS:
                        raise ParameterError(f"{leftToken.value.lower()} does not support complex numbers", leftToken.position)
                    toBePassed.value = REGISTRY.execute(COMPLEX_FUNCTIONS[leftToken.value], toBePassed.value)
                elif leftToken.value in ('CONJ', 'RE', 'IM'): #these also accept real numbers
                    toBePassed.value = REGISTRY.execute(COMPLEX_FUNCTIONS[leftToken.value], toBePassed.value)
                if leftToken.value == 'SIN':
                    toBePassed.value = REGISTRY.execute("sine", toBePassed.value)
                elif leftToken.value == 'COS':
                    toBePassed.value = REGISTRY.execute("cosine", toBePassed.value)
                elif leftToken.value ==  'TAN':
                    toBePassed.value = REGISTRY.execute("tangent", toBePassed.value)
                elif leftToken.value == 'ARCSINE':
                    toBePassed.value = REGISTRY.execute("arcsine", toBePassed.value)
                elif leftToken.value == 'ABS':
                    toBePassed.value = REGISTRY.execute("absolute", toBePassed.value)
                elif leftToken.value == 'CEIL':
                    toBePassed.value = REGISTRY.execute("ceil", toBePassed.value)
                elif leftToken.value == 'FLOOR':
                    toBePassed.value = REGISTRY.execute("floor", toBePassed.value)
                elif leftToken.value == 'SQRT':
                    if self.complexMode and toBePassed.value < 0: #only in complex mode
                        toBePassed.value = REGISTRY.execute("complex_sqrt_negative", toBePassed.value)
                    else:
                        toBePassed.value = REGISTRY.execute("sqrt", toBePassed.value)
                elif leftToken.value == 'CBRT':
                    toBePassed.value = REGISTRY.execute("cbrt", toBePassed.value)
                elif leftToken.value in ('LOG', 'LN'):
                    toBePassed.value = REGISTRY.execute("log", toBePassed.value)
                elif leftToken.value in MULTI_ARGUMENT:
                    toBePassed.value = REGISTRY.execute(MULTI_ARGUMENT[leftToken.value], toBePassed.value)
                elif leftToken.value == 'RANDOM': #random wihout setting the seed, just a maximum value
                    toBePassed.value = REGISTRY.execute("output_random", toBePassed.value, self.generator)

            elif isinstance(toBePassed, ComplexToken): #these tokens have multiple arguments and must be processed differently
                if any(isinstance(v.value, Complex) for v in toBePassed.getValueArray()):
                    raise ParameterError(f"{leftToken.value.lower()} does not support complex numbers", leftToken.position)
                name = 'log' if leftToken.value == 'LOG' else MULTI_ARGUMENT.get(leftToken.value)
                if name is None:
                    raise ParameterError(f"{leftToken.value.lower()} takes one argument", leftToken.position)
                toBePassed = self.DecideRes(REGISTRY.execute(name, *[v.value for v in toBePassed.getValueArray()]))
                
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
            leftToken.value = REGISTRY.execute("factorial", leftToken.value)
            self.EatToken('FACT')


        if self.token.type == 'POWER':
            self.EatToken('POWER')

            leftToken.value = REGISTRY.execute("power", leftToken.value, self.Power().value)
            
        return leftToken

    def MulDiv(self):
        leftToken = self.Power()

        while self.token.type == 'MUL' or self.token.type == 'DIV' or self.token.type == 'MOD' or self.token.type == 'DIVINT':
            currentToken = self.token

            if currentToken.type == 'MUL':
                self.EatToken('MUL')
                leftToken.value = REGISTRY.execute("multiply", leftToken.value, self.Power().value)

            elif currentToken.type == 'DIV':
                self.EatToken('DIV')
                leftToken.value = REGISTRY.execute("divide", leftToken.value, self.Power().value)
                
            elif currentToken.type == 'MOD':
                self.EatToken('MOD')
                leftToken.value = REGISTRY.execute("modulus", leftToken.value, self.Power().value)
                
            elif currentToken.type == 'DIVINT':
                self.EatToken('DIVINT')
                leftToken.value = REGISTRY.execute("int_divide", leftToken.value, self.Power().value)

        return leftToken

    def AddSub(self):
        leftToken = self.MulDiv()

        while self.token.type == 'PLUS' or self.token.type == 'MINUS':
            currentToken = self.token

            if currentToken.type == 'PLUS':
                self.EatToken('PLUS')
                leftToken.value = REGISTRY.execute("add", leftToken.value, self.MulDiv().value)

            elif currentToken.type == 'MINUS':
                self.EatToken('MINUS')
                leftToken.value = REGISTRY.execute("subtract", leftToken.value, self.MulDiv().value)

        return leftToken

    def ResetParser(self, newTokensArray, newAngleUnit, generatorObject, newVariableVal, complexMode=False):
        '''Resets the parser. Useful for when a parser object is used several times.'''
        self.idx = 0
        self.tokensArray : list = newTokensArray
        self.token : Token = self.tokensArray[self.idx]
        self.angleUnit : str = newAngleUnit
        self.generator = generatorObject
        self.variableVal = newVariableVal
        self.complexMode = complexMode
