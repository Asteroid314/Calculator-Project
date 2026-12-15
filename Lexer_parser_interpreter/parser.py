from .errors import *
from .lexer import *
from Calculate.registry import REGISTRY

class Parser:
    def __init__(self):
        self.idx = 0
        self.tokensArray = None
        self.token = None
        self.angleUnit = 'degree'
        self.randomGenerator = None
        self.generator = None
        self.variableVal = None

    def IncrementCharacter(self):
        self.idx += 1
        if self.token.type != 'EOL':
            self.token = self.tokensArray[self.idx]
            return self.token
        return False

    def EatToken(self, tokenType):
        if self.token.type == tokenType: #therefore it is correct
            self.IncrementCharacter()
        else:
            raise EatingTokenError(f"The token type you are inputting does not match the current token type: inputted type {tokenType}, correct type {self.token.type}")
        
    def DecideRes(self, var): #takes in a value and returns either a flt or int token
        if not var % 1:
            return Token("INT", var)
        else:
            return Token("FLT", var)
        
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
            if curr_token.value != self.variableVal: #variable has not been initialised
                return self.DecideRes(self.variableVal)
            
        elif curr_token.type == 'NEGATE':
            self.EatToken("NEGATE")
            
        elif curr_token.type != 'LPAREN':
            raise InvalidExpressionError("The expression is invalid at index: ", self.idx)
        
        if (self.token.type == 'LPAREN' and curr_token.type == 'NEGATE' or curr_token.type == 'LPAREN'): #one of two possibilities, -() or ()
            if curr_token.type == 'NEGATE':
                negative = True
            multiArguments = False
                
            self.EatToken('LPAREN')
            
            result = self.AddSub()
            if negative:
                result.value = 0 - result.value #negating the value
            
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
        negative = False
        leftToken = self.Factor()
        
        if leftToken.type == 'NEGATE' and self.token.type == 'FUNCTION': #we are checking for a negate token before a function, which just negates the output val
            negative = True
            leftToken = self.Factor()
        
        if leftToken.type == 'FUNCTION':
            if self.token.type != 'LPAREN': #all of these functions NEED a left parenthesis after the function, so should error if this is not met.
                raise InvalidExpressionError("There are no brackets after the function!")
            toBePassed = self.Factor() #as there will be a bracketed expression in it
            
            if isinstance(toBePassed, Token):
                if leftToken.value == 'SIN':
                    toBePassed.value = REGISTRY.execute("sine", REGISTRY.execute("deg_to_rad", toBePassed.value))
                elif leftToken.value == 'COS':
                    toBePassed.value = REGISTRY.execute("cosine", REGISTRY.execute("deg_to_rad", toBePassed.value))
                elif leftToken.value ==  'TAN':
                    toBePassed.value = REGISTRY.execute("tangent", REGISTRY.execute("deg_to_rad", toBePassed.value))
                elif leftToken.value == 'ARCSINE':
                    if self.angleUnit == 'degree':
                        toBePassed.value = REGISTRY.execute("rad_to_deg", REGISTRY.execute("arcsine", toBePassed.value))
                    elif self.angleUnit == 'radian':
                        toBePassed.value = REGISTRY.execute("arcsine", toBePassed.value)
                elif leftToken.value == 'SQRT':
                    toBePassed.value = REGISTRY.execute("sqrt", toBePassed.value)
                elif leftToken.value == 'CBRT':
                    toBePassed.value = REGISTRY.execute("cbrt", toBePassed.value)
                elif leftToken.value == 'LOG':
                    toBePassed.value = REGISTRY.execute("log", toBePassed.value)
                elif leftToken.value == 'RANDOM': #random wihout setting the seed, just a maximum value
                    toBePassed.value = REGISTRY.execute("output_random", toBePassed.value, self.generator)

            elif isinstance(toBePassed, ComplexToken): #these tokens have multiple arguments and must be processed differently
                if leftToken.value == 'LOG':
                    if toBePassed.ReturnArrayLen() == 2: #correct for log
                        toBePassed = self.DecideRes(REGISTRY.execute("log", toBePassed.AccessIndex(0), toBePassed.AccessIndex(1)))
                elif leftToken.value == 'HCF':
                    toBePassed = self.DecideRes(REGISTRY.execute("hcf", *[v.value for v in toBePassed.getValueArray()]))
                elif leftToken.value == 'LCM':
                    toBePassed = self.DecideRes(REGISTRY.execute("lcm", *[v.value for v in toBePassed.getValueArray()]))
                    
            if negative:
                toBePassed.value = 0 - toBePassed.value
            return toBePassed
        
        return leftToken   

    def Power(self):
        leftToken = self.FunctionsParsing()
        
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

    def ResetParser(self, newTokensArray, newAngleUnit, generatorObject, newVariableVal):
        self.idx = 0
        self.tokensArray : list = newTokensArray
        self.token : Token = self.tokensArray[self.idx]
        self.angleUnit : str = newAngleUnit
        self.generator = generatorObject
        self.variableVal = newVariableVal