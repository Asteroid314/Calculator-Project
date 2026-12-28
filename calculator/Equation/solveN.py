from ..Lexer_parser_interpreter.lexer import Lexer
from ..Lexer_parser_interpreter.parser import Parser
from ..Lexer_parser_interpreter.tokens import *
from .errors import *

class SolveN:
    def __init__(self, expr, angleUnit, generator, precision=3, tolerance=1e-6):
        self.expr = expr #an expression that has not yet been tokenized
        self.angleUnit = angleUnit
        self.generator = generator
        self.precision = precision #how many dp to round the final results to
        self.tolerance = tolerance
        self.parser = Parser() #the same parser will be used to parse all inputs and will never need to be different
        self.LeftSideLexer = Lexer()
        self.RightSideLexer = Lexer()
        self.results = []
        self.lhs = None
        self.rhs = None
        self.leftTokens = None
        self.rightTokens = None
        
    def CopyTokens(self, data, variableValue):
        '''A recursive function that creates a deep copy of lexer tokens, meaning that the lexer does not need to be reinitialised
        which would waste a lot of memory / time. Each variable in the copy takes the value variableValue'''
        if type(data) == list:
            return [self.CopyTokens(item, variableValue) for item in data]
        if hasattr(data, 'type') and hasattr(data, 'value'):
            return Token(data.type, variableValue if data.type == 'VAR' else data.value)
        else:
            raise MalformationError("Only tokens should be passed into this function")
            
    def CheckForEditingUndefined(self, **operands):
        for name, val in operands.items():
            if val is None:
                raise UndefinedError(f"You are trying to edit {name} before it has a value")
        
    def ValidateInputSides(self):
        '''Checks for variables on at least one side of the expression. Requires self.lhs and self.rhs to have values'''
        self.CheckForEditingUndefined(lhs=self.lhs, rhs=self.rhs)
        leftCount = 0
        rightCount = 0
        for char in self.lhs:
            if char == 'X':
                leftCount += 1
        for char in self.rhs:
            if char == 'X':
                rightCount += 1
        
        if leftCount == 0 and rightCount == 0:
            raise MalformationError("Neither side of the input contains a variable when it must do.")
        
    def SplitInput(self):
        '''This function performs validation to make sure SolveN input is of a desired type, 
        and then returns the index of the seperator'''
        if not isinstance(self.expr, str): raise TypeError("The inputted expression does not match the desired data type")
        if self.expr.count("=") != 1: raise MalformationError("Expression must contain only one '='. ")
        
        self.lhs, self.rhs = self.expr.split("=")
        
        if (not self.lhs.strip()) or (not self.rhs.strip()):
            raise UndefinedError("One of the sides of your expression is undefined.")
        self.ValidateInputSides()
    
    def InitialiseLexersAndTokens(self):
        '''This just resets the lexers and their tokens. Cannot be called before splitting the input since it accesses the lhs and rhs.'''
        self.CheckForEditingUndefined(lhs=self.lhs, rhs=self.rhs)
        self.LeftSideLexer.ResetInitialise(self.lhs)
        self.leftTokens = self.LeftSideLexer.ParseText()
        self.RightSideLexer.ResetInitialise(self.rhs)
        self.rightTokens = self.RightSideLexer.ParseText()
        
    
    def EvaluateDifference(self, variableValue):
        '''Takes in an argument which is an expression to be solved, with two sides seperated by an = character
        and returns the difference between two sides'''
        self.CheckForEditingUndefined(leftTokens=self.leftTokens, rightTokens=self.rightTokens)
        
        self.parser.ResetParser(self.CopyTokens(self.leftTokens, variableValue), self.angleUnit, self.generator)
        left_res = self.parser.Parse().value # Parse() requires the whole side to be consumed
        self.parser.ResetParser(self.CopyTokens(self.rightTokens, variableValue), self.angleUnit, self.generator)
        right_res = self.parser.Parse().value
        
        return left_res - right_res
        
    def AddToResults(self, toCheck):
        '''A method to verify that the root being added is not already in the results list'''
        if round(toCheck, self.precision) not in self.results:
            self.results.append(round(toCheck, self.precision))
        
    def SolveN(self): #assumes that expr is two expressions seperated by a = with variables on either or both sides. Uses incrementation of the X variable
        #first find the seperator between two sides.
        prevDifference = None
        prevXval = None
        self.results = [] #resetting results.
        step : int = 1
        variableValue = -1000
        
        self.SplitInput() #we must split the input before working with the two sides
        self.InitialiseLexersAndTokens()
                
        while variableValue <= 1000:
            difference = self.EvaluateDifference(variableValue)
            #now we check for changes in sign
            if prevDifference is not None:
                if (prevDifference < 0 and difference >= 0) or (prevDifference >= 0 and difference < 0): #arbritary distance value that triggers when two functions get close enough to one another, causing more precise incrementation
                    left, right, leftX, rightX = prevDifference, difference, prevXval, variableValue
                    for _ in range(100):
                        midpoint = (leftX + rightX) / 2
                        evaulatedResult = self.EvaluateDifference(midpoint)
                        
                        if abs(evaulatedResult) < self.tolerance:
                            break
                        
                        elif (left < 0 and evaulatedResult < 0) or (left >= 0 and evaulatedResult >= 0):
                            leftX = midpoint
                            left = evaulatedResult
                        else:
                            rightX = midpoint
                            right = evaulatedResult
                    self.AddToResults(midpoint)
                    
            if abs(difference) < self.tolerance:
                self.AddToResults(variableValue)
                    
            prevDifference = difference
            prevXval = variableValue
            
            variableValue += step

        return self.results