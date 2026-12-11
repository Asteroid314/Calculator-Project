from . import lexer, parser, settings
from Graphing import grapher

def RunTerminal(message, shouldReturn):
    angleUnit = 'degree' #defaults to this
    myLexer = lexer.Lexer() #cba to get better method
    myParser = parser.Parser()

    print(message)
    
    while True:
        uinput = input('> ')
        if uinput == 'M': #a menu call has been made, no point to even start lexing
            menuInput = input("You have entered the menu, type C to start calculating again, type G to enter graphing mode or S for settings: ")
            if menuInput == 'C':
                continue
            elif menuInput == 'G': #the user has entered graphing mode
                grapher.create_y_vals()
            elif menuInput == 'S':
                angleUnit, mode = settings.DisplaySettingsMenu()
                
        else:
            myLexer.ResetInitialise(uinput, 0)
            lexedTokens = myLexer.ParseText()
            myParser.ResetParser(lexedTokens, angleUnit)
            parsedResult = myParser.AddSub()
            if shouldReturn:
                return parsedResult
            
            print(parsedResult.value)