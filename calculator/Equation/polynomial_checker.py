from .errors import *
from ..Lexer_parser_interpreter.lexer import Lexer
from ..Lexer_parser_interpreter.parser import Parser

class PolynomialChecker:
    '''A simple class to determine if an expression containing X as the variable is polynomial or not'''
    
    def __init__(self, expr, desiredMaxDegree):
        self.expr = self.Validate(expr)
        self.lexer = Lexer()
        self.parser = Parser()
        self.desiredMaxDegree = desiredMaxDegree
        self.constantTerm = 0 #the term that will not be included when 
        self.resultsDict = {}
    
    def Validate(self, expr) -> str:
        if not expr:
            return MalformationError("Expression cannot be empty")
        return expr
    
    def Evaluate(self, toBeInitialised: str, angleUnit='degree', generator=None, variableValue=0) -> int:
        '''This method tokenizes and parses a string in order to get a numerical value from it'''
        self.lexer.ResetInitialise(toBeInitialised)
        tokens = self.lexer.ParseText()
        self.parser.ResetParser(tokens, angleUnit, generator, variableValue)
        result = self.parser.AddSub()
        return result.value
    
    def AddToResultsDict(self, index, value):
        '''Validates the value you are adding to the results dictionary'''
        if (index != 0 and not index) or (not value):
            raise UndefinedError("You are trying to add undefined indexes and values to the results dictionary")
        
        if index not in self.resultsDict.keys():
            self.resultsDict[index] = value
        else:
            self.resultsDict[index] += value

    def GetPowers(self) -> list:
        '''This seperates the polynomial out into its individual terms and then adds the sum of terms of each power to a dictionary'''
        results = self.expr.replace('-', ' -').replace('+', ' ').split()
        for result in results:
            xCount = 0
            for idx, char in enumerate(result):
                if char == 'X':
                    xCount += 1
                    if idx == 0: #first character
                        self.AddToResultsDict(self.Evaluate(result[idx + 2:]), 1)
                    else:
                        if idx < len(result) - 2 and result[idx + 1] == '^':
                            self.AddToResultsDict(self.Evaluate(result[idx + 2:]), self.Evaluate(result[:idx]))
                        else:
                            self.AddToResultsDict(1, self.Evaluate(result[:idx]))
            if not xCount:
                self.AddToResultsDict(0, self.Evaluate(result))
        
        
        return self.resultsDict
    
    def IsDesiredPolynomial(self):
        '''Can only be ran after GetPowers. Checks if the polynomial is what the user wanted'''
        if not self.resultsDict:
            raise UndefinedError("You are trying to compare results dict before it is defined.")
        
        return max(self.resultsDict.keys()) == self.desiredMaxDegree
        
    def PerformDiscriminant(self, results): #incomplete
        if self.IsDesiredPolynomial(self.GetPowers()):
            if self.desiredMaxDegree == 2 and len(results) == 2: #it is a quadratic
                print(results)
            elif self.desiredMaxDegree == 3 and len(results) == 3: #it is a cubic
                print(results)
            elif self.desiredMaxDegree == 4 and len(results) == 4: #it is a quartic
                print(results)
        else:
            raise MalformationError("The polynomial's maximum degree was not what you were looking for")