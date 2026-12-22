from ..Lexer_parser_interpreter import lexer, parser

class NumericalDifferentiator:
    '''This class takes an expression with a known value of X and calculates the derivative as well as turning points.
    May add more in the future.'''
    def __init__(self, expr, variableVal):
        self.expr = expr
        self.variableVal = variableVal
        self.lexer = lexer.Lexer()
        self.parser = parser.Parser()
        self.ans = None
        self.h = 1e-5 #h cannot be too small but still needs to be small to implement differentiation from first principles
        
    def InitialiseLexer(self):
        self.lexer.ResetInitialise(self.expr)
        tokens = self.lexer.ParseText()    
    
    def Evaluate(self, tokens, angleUnit, generator):
        self.parser.ResetParser(tokens, angleUnit, generator, self.variableVal)
        return self.parser.AddSub().value
        
    def findDerivative(self, angleUnit, generator): #uses differentiation from first principles to find the result of a derivative
        return (self.Evaluate(self.variableVal + self.h, angleUnit, generator) - self.Evaluate(self.variableVal - self.h, angleUnit, generator)) / (2 * self.h)