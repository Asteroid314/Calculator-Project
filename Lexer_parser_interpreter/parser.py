from .errors import *
from .lexer import *
from Calculate.registry import execute

class Parser:
    def __init__(self):
        self.idx = 0
        self.tokensArray = None
        self.token = None
        self.angleUnit = 'degree'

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
        
    def Factor(self):
        curr_token = self.token
        if curr_token.type == 'INT':
            self.EatToken('INT')
                
        elif curr_token.type == 'FLT':
            self.EatToken('FLT')
            
        elif curr_token.type == 'FUNCTION':
            self.EatToken('FUNCTION')
            
        elif curr_token.type == 'VAR':
            self.EatToken('VAR')
        
        elif (curr_token.type == 'NEGATE' or curr_token.type == 'LPAREN'): #one of two possibilities, -() or ()
            negative = False
            
            if curr_token.type == 'NEGATE':
                negative = True
                self.EatToken('NEGATE')
                
            if self.token.type == 'LPAREN':
                self.EatToken('LPAREN')
                result = self.AddSub()
                if negative:
                    result.value = 0 - result.value #negating the value

                self.EatToken('RPAREN')
                return result
            
            elif self.token.type == 'FUNCTION':
                self.EatToken('FUNCTION')
                
            else:
                raise InvalidExpressionError("The expression is valid at index: ", self.idx)
        else:
            raise InvalidExpressionError("The expression is invalid at index: ", self.idx)
        
        return curr_token
    
    def FunctionsParsing(self):
        leftToken = self.Factor()
        
        if leftToken.type == 'FUNCTION':
            
            if self.token.type != 'LPAREN': #all of these functions NEED a left parenthesis after the function, so should error if this is not met.
                raise InvalidExpressionError("There are no brackets after the function!")
            toBePassed = self.Factor() #as there will be a bracketed expression in it
            
            if leftToken.value == 'SIN':
                toBePassed.value = execute("sine", execute("deg_to_rad", toBePassed.value))
            elif leftToken.value == 'COS':
                toBePassed.value = execute("cosine", execute("deg_to_rad", toBePassed.value))
            elif leftToken.value == 'TAN':
                toBePassed.value = execute("tangent", execute("deg_to_rad", toBePassed.value))
            elif leftToken.value == 'SQRT':
                toBePassed.value = execute("sqrt", toBePassed.value)
            elif leftToken.value == 'CBRT':
                toBePassed.value = execute("cbrt", toBePassed.value)
            elif leftToken.value == 'ARCSINE':
                if self.angleUnit == 'degree':
                    toBePassed.value = execute("rad_to_deg", execute("arcsine", toBePassed.value))
                elif self.angleUnit == 'radian':
                    toBePassed = execute("arcsine", toBePassed.value)
                
            return toBePassed
        return leftToken   

    def Power(self):
        leftToken = self.FunctionsParsing()
        
        if self.token.type == 'FACT' and leftToken.type == 'INT':
            leftToken.value = execute("factorial", leftToken.value)
            self.EatToken('FACT')


        if self.token.type == 'POWER':
            self.EatToken('POWER')

            leftToken.value = execute("power", leftToken.value, self.Power().value)
            
        return leftToken

    def MulDiv(self):
        leftToken = self.Power()

        while self.token.type == 'MUL' or self.token.type == 'DIV' or self.token.type == 'MOD':
            currentToken = self.token

            if currentToken.type == 'MUL':
                self.EatToken('MUL')
                leftToken.value = execute("multiply", leftToken.value, self.Power().value)

            elif currentToken.type == 'DIV':
                self.EatToken('DIV')
                leftToken.value = execute("divide", leftToken.value, self.Power().value)
                
            elif currentToken.type == 'MOD':
                self.EatToken('MOD')
                leftToken.value = execute("modulus", leftToken.value, self.Power().value)

        return leftToken

    def AddSub(self):
        leftToken = self.MulDiv()

        while self.token.type == 'PLUS' or self.token.type == 'MINUS':
            currentToken = self.token

            if currentToken.type == 'PLUS':
                self.EatToken('PLUS')
                leftToken.value = execute("add", leftToken.value, self.MulDiv().value)

            elif currentToken.type == 'MINUS':
                self.EatToken('MINUS')
                leftToken.value = execute("subtract", leftToken.value, self.MulDiv().value)

        return leftToken

    def ResetParser(self, newTokensArray, newAngleUnit):
        self.idx = 0
        self.tokensArray : list = newTokensArray
        self.token : Token = self.tokensArray[self.idx]
        self.angleUnit : str = newAngleUnit