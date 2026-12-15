from Lexer_parser_interpreter.lexer import Lexer
from Lexer_parser_interpreter.parser import Parser

def solveN(expr, angleUnit, generator): #assumes that expr is two expressions seperated by a = with variables on either or both sides. Uses incrementation of the X variable
    #first find the seperator between two sides.
    results_arr = []
    for idx in range(0, len(expr)-1):
        if expr[idx] == '=':
            leftSide = expr[:idx]
            rightSide = expr[idx+1:]
            leftSideLexer = Lexer()
            rightSideLexer = Lexer()
            parser = Parser()
            for variableValue in range(-100000, 100000): #from -1000 to 1000, 3dp
                leftSideLexer.ResetInitialise(leftSide, variableValue/100)
                rightSideLexer.ResetInitialise(rightSide, variableValue/100)
                leftSideTokens = leftSideLexer.ParseText()
                rightSideTokens = rightSideLexer.ParseText()
                
                parser.ResetParser(leftSideTokens, angleUnit, generator)
                left_res = parser.AddSub()
                parser.ResetParser(rightSideTokens, angleUnit, generator)
                right_res = parser.AddSub()
                if abs(left_res.value - right_res.value) < 1e-2:
                    results_arr.append(variableValue/100)
    return results_arr