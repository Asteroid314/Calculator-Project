from Lexer_parser_interpreter.lexer import Lexer
from Lexer_parser_interpreter.parser import Parser


def SolveN(expr, angleUnit, generator, precision=4): #assumes that expr is two expressions seperated by a = with variables on either or both sides. Uses incrementation of the X variable
    #first find the seperator between two sides.
    resultsSet = set()
    prevDistance = None
    prevXval = None
    
    def EvaluateDifference(value):
        
        leftSideLexer.ResetInitialise(leftSide)
        rightSideLexer.ResetInitialise(rightSide)
        leftSideTokens = leftSideLexer.ParseText()
        rightSideTokens = rightSideLexer.ParseText()
        
        
        parser.ResetParser(leftSideTokens, angleUnit, generator, value)
        left_res = parser.AddSub().value
        parser.ResetParser(rightSideTokens, angleUnit, generator, value)
        right_res = parser.AddSub().value
        return left_res - right_res
    
    
    for idx in range(0, len(expr)-1):
        if expr[idx] == '=':
            leftSide = expr[:idx]
            rightSide = expr[idx+1:]
            leftSideLexer = Lexer()
            rightSideLexer = Lexer()
            leftSideLexer.ResetInitialise(leftSide)
            rightSideLexer.ResetInitialise(rightSide)
            
            parser = Parser()
            
    for variableValue in range(-1000, 1000): #from -1000 to 1000, 3dp
        difference = EvaluateDifference(variableValue)
        #now we check for changes in sign
        if prevDistance is not None:
            if (prevDistance < 0 and difference >= 0) or (prevDistance >= 0 and difference < 0): #arbritary distance value that triggers when two functions get close enough to one another, causing more precise incrementation
                while abs(prevXval - variableValue) > 1e-6:
                    midpoint = (prevXval + variableValue) / 2
                    evaulatedResult = EvaluateDifference(midpoint)
                
                    print(midpoint, evaulatedResult)
                    
                    if evaulatedResult == 0:
                        break
                    
                    elif (prevDistance < 0 and evaulatedResult < 0) or (prevDistance >= 0 and evaulatedResult >= 0):
                        prevXval = midpoint
                    else:
                        variableValue = midpoint
                resultsSet.add(round(midpoint, precision))
        prevDistance = difference
        prevXval = variableValue
                    

    return list(resultsSet)