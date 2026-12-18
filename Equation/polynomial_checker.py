from .errors import *
from Lexer_parser_interpreter.lexer import Lexer
from Lexer_parser_interpreter.parser import Parser

class PolynomialChecker:
    '''A simple class to determine if an expression containing X as the variable is polynomial or not'''
    
    def __init__(self, expr, minDegree=0):
        self.expr = self.Validate(expr)
        self.lexer = Lexer()
        self.parser = Parser()
        self.minDegree = minDegree
    
    def Validate(self, expr) -> str:
        if not expr:
            return MalformationError("Expression cannot be empty")
        return expr
    
    def Evaluate(self, toBeInitialised: str, angleUnit=None, generator=None, variableValue=None) -> int:
        '''This method tokenizes and parses a string in order to get a numerical value from it'''
        self.lexer.ResetInitialise(toBeInitialised)
        tokens = self.lexer.ParseText()
        self.parser.ResetParser(tokens, angleUnit, generator, variableValue)
        result = self.parser.AddSub()
        return result.value

    def SeperatePolynomial(self) -> list:
        '''This seperates the polynomial out into a list of the power after the term and each X term'''
        resultsArr = []
        xIdx = 0
        powerIdx = 0
        bracketed = 0
        for idx, char in enumerate(self.expr):
            if char == 'X':
                xIdx = idx
            elif char == '(': #expression has been bracketed so we treat it differently
                bracketed += 1
            elif char == ')':
                bracketed -= 1
            if ((char == '+' or char == '-') and bracketed == 0) or char == self.expr[-1]: #meaning the power after the X term has been cut off
                powerIdx = idx
                if char != self.expr[-1]: #we can append it normally
                    resultsArr.append(self.expr[xIdx + 2:powerIdx])
                else:
                    resultsArr.append(self.expr[xIdx + 2:])
        return resultsArr
    
    def IsPolynomial(self, powersArray, angleUnit='degree', generator=None, variableValue=None): #we will not be working with generator or variable value, angle unit is defaulted to degrees
        results = []
        '''This method just goes through the powers array, evaluates it and from that can decide if the expression is polynomial or not.'''
        for power in powersArray:
            results.append(self.Evaluate(power, angleUnit, generator, variableValue))
            
        if max(results) >= self.minDegree:
            return True
        else:
            return False