from Lexer_parser_interpreter.lexer import Lexer
from Lexer_parser_interpreter.parser import Parser


def SolveN(expr, angleUnit, generator): #assumes that expr is two expressions seperated by a = with variables on either or both sides. Uses incrementation of the X variable
    #first find the seperator between two sides.
    results_arr = []
    for idx in range(0, len(expr)-1):
        if expr[idx] == '=':
            leftSide = expr[:idx]
            rightSide = expr[idx+1:]
            leftSideLexer = Lexer()
            rightSideLexer = Lexer()
            parser = Parser()
            
    for variableValue in range(-1000, 1000): #from -1000 to 1000, 3dp
        leftSideLexer.ResetInitialise(leftSide)
        rightSideLexer.ResetInitialise(rightSide)
        leftSideTokens = leftSideLexer.ParseText()
        rightSideTokens = rightSideLexer.ParseText()

        parser.ResetParser(leftSideTokens, angleUnit, generator, variableValue)
        left_res = parser.AddSub().value
        parser.ResetParser(rightSideTokens, angleUnit, generator, variableValue)
        right_res = parser.AddSub().value
        difference = abs(left_res - right_res)

        #now we check for values that are getting close to one another
        if difference < 1:
            for secondVariableValue in range(1000):
                close_results = []
                leftSideLexer.ResetInitialise(leftSide)
                rightSideLexer.ResetInitialise(rightSide)
                leftSideTokens = leftSideLexer.ParseText()
                rightSideTokens = rightSideLexer.ParseText()


                if secondVariableValue != 0:
                    new_iter = variableValue + (secondVariableValue / 1000)
                    parser.ResetParser(leftSideTokens, angleUnit, generator, new_iter)
                    left_res = parser.AddSub().value
                    parser.ResetParser(rightSideTokens, angleUnit, generator, new_iter)
                    right_res = parser.AddSub().value
                    if abs(left_res - right_res) < 1e-2:
                        close_results.append(new_iter)
            if close_results:
                results_arr.append(sum(close_results)/len(close_results))

    return results_arr