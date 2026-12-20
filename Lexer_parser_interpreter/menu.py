from . import lexer, parser, settings, settings_menu, display, answer, safety
from Graphing import grapher
from Calculate import registry
from Equation import equationmenu

def RunTerminal(message):
    settings.set_angle_unit("degree") #defaults to this
    mode = 'normal'
    generation = registry.REGISTRY.execute("new_generation")
    myLexer = lexer.Lexer()
    myParser = parser.Parser()

    print(message)
    
    while True:
        try:
            uinput = input('> ')
        except (EOFError, KeyboardInterrupt):
            print()
            break
        try:
            if uinput == 'M': #a menu call has been made, no point to even start lexing
                menuInput = input("You have entered the menu, type C to start calculating again, type G to enter graphing mode, S for settings, E for equation solvers: ")
                if menuInput == 'C':
                    continue
                elif menuInput == 'G': #the user has entered graphing mode
                    grapher.create_y_vals(settings.angle_unit)
                elif menuInput == 'S':
                    mode = settings_menu.DisplaySettingsMenu(mode)
                elif menuInput == 'E':
                    equationmenu.initialise(settings.angle_unit, generation)
            
            elif uinput.strip().lower() == "help" or uinput.strip().lower().startswith("help "):
                print(registry.REGISTRY.help(uinput.strip()[4:]))

            elif uinput.strip().lower() in ("quit", "exit"):
                print("Goodbye.")
                break
                    
            else:
                uinput = answer.substitute_ans(uinput)
                myLexer.ResetInitialise(uinput)
                lexedTokens = myLexer.ParseText()
                myParser.ResetParser(lexedTokens, settings.angle_unit, generation, 0) #0 is default variable set value
                parsedResult = myParser.AddSub()
                answer.store_result(parsedResult.value)
                print(display.format_number(parsedResult.value))
        except Exception as error:
            safety.report_error(error)
