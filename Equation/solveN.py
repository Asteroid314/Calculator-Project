from Lexer_parser_interpreter.lexer import Lexer
from Lexer_parser_interpreter.parser import Parser


def SolveN(expr, angleUnit, generator): #assumes that expr is two expressions seperated by a = with variables on either or both sides. Uses incrementation of the X variable
    #first find the seperator between two sides.
    resultsSet = set()
    
    def EvaluateDifference(value):
        parser.ResetParser(leftSideTokens, angleUnit, generator, value)
        left_res = parser.AddSub().value
        parser.ResetParser(rightSideTokens, angleUnit, generator, value)
        right_res = parser.AddSub().value
        return abs(left_res - right_res)
    
    def AddRoot(resultsSet : list, newRoot, tolerance=0.1): #this just averages similar roots
        for result in resultsSet.copy():
            if abs(result - newRoot) < tolerance:
                resultsSet.remove(result)
                resultsSet.add((result + newRoot) / 2)
                return 
        resultsSet.add(newRoot)
    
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
        closeResults = []
        if difference < 5: #arbritary distance value that triggers when two functions get close enough to one another, causing more precise incrementation
            for secondVariableValue in range(-1000, 1000):
                leftSideLexer.ResetInitialise(leftSide)
                rightSideLexer.ResetInitialise(rightSide)
                leftSideTokens = leftSideLexer.ParseText()
                rightSideTokens = rightSideLexer.ParseText()

                newVariableValue = variableValue + (secondVariableValue / 1000)
                accurateDistance = EvaluateDifference(newVariableValue)
                if accurateDistance < 1e-2:
                    closeResults.append(newVariableValue)
        
            if closeResults:
                closeResults.sort()
                results = [closeResults[0]]
                for result in closeResults[1:]:
                    if result - results[-1] <= 2e-1:
                        results.append(result)
                    else:
                        average = sum(results)/len(results)
                        AddRoot(resultsSet, average, 0.1)
                        results = [result]
                #offload last item
                if results:
                    average = sum(results)/len(results)
                    AddRoot(resultsSet, average, 0.1)
                    

    return list(resultsSet)