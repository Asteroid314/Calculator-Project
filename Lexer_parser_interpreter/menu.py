from . import lexer, parser, settings
from Graphing import grapher
from Calculate import registry
from Equation import equationmenu

def RunTerminal(message, shouldReturn):
    angleUnit = 'degree' #defaults to this
    mode = 'normal'
    generation = registry.REGISTRY.execute("new_generation")
    myLexer = lexer.Lexer()
    myParser = parser.Parser()

    print(message)
    
    while True:
        uinput = input('> ')
        if uinput == 'M': #a menu call has been made, no point to even start lexing
            menuInput = input("You have entered the menu, type C to start calculating again, type G to enter graphing mode, S for settings, E for equation solvers: ")
            if menuInput == 'C':
                continue
            elif menuInput == 'G': #the user has entered graphing mode
                grapher.create_y_vals(angleUnit)
            elif menuInput == 'S':
                angleUnit, mode = settings.DisplaySettingsMenu(angleUnit, mode)
            elif menuInput == 'E':
                equationmenu.initialise(angleUnit, generation)
                
        else:
            myLexer.ResetInitialise(uinput)
            lexedTokens = myLexer.ParseText()
            myParser.ResetParser(lexedTokens, angleUnit, generation, 0) #0 is default variable set value
            parsedResult = myParser.AddSub()
            if shouldReturn:
                return parsedResult
            print(parsedResult.value)