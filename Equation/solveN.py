from Lexer_parser_interpreter.lexer import Lexer
from Lexer_parser_interpreter.parser import Parser


def SolveN(expr, angleUnit, generator): #assumes that expr is two expressions seperated by a = with variables on either or both sides. Uses incrementation of the X variable
    #first find the seperator between two sides.
    results_set = set()
    
    def EvaluateDifference(value):
        parser.ResetParser(leftSideTokens, angleUnit, generator, value)
        left_res = parser.AddSub().value
        parser.ResetParser(rightSideTokens, angleUnit, generator, value)
        right_res = parser.AddSub().value
        return abs(left_res - right_res)
    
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
        difference = EvaluateDifference(variableValue)

        #now we check for values that are getting close to one another
        if difference < 5:
            close_results = []
            for secondVariableValue in range(-1000, 1000):
                leftSideLexer.ResetInitialise(leftSide)
                rightSideLexer.ResetInitialise(rightSide)
                leftSideTokens = leftSideLexer.ParseText()
                rightSideTokens = rightSideLexer.ParseText()

                newVariableValue = variableValue + (secondVariableValue / 1000)
                accurateDistance = EvaluateDifference(newVariableValue)
                if accurateDistance < 1e-2:
                    close_results.append(newVariableValue)
        
            if close_results:
                for close_result in close_results:
                    avg = 0
                    times = 0
                    for second_close_result in close_results:
                        if abs(second_close_result - close_result) <= 1e-2:
                            avg += second_close_result
                            times += 1
                    results_set.add(round(avg / times, 3))

    return list(results_set)