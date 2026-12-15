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
            leftSideLexer.ResetInitialise(leftSide)
            rightSideLexer.ResetInitialise(rightSide)
            leftSideTokens = leftSideLexer.ParseText()
            rightSideTokens = rightSideLexer.ParseText()
            
    for variableValue in range(-1000000, 1000000): #from -1000 to 1000, 3dp
        parser.ResetParser(leftSideTokens, angleUnit, generator, variableValue/1000)
        left_res = parser.AddSub().value
        print(left_res)
        parser.ResetParser(rightSideTokens, angleUnit, generator, variableValue/1000)
        right_res = parser.AddSub().value

        if abs(left_res - right_res) < 1e-3 and ((not results_arr) or abs(results_arr[-1] - left_res) > 1e-3):
            results_arr.append(variableValue/1000)

    return results_arr