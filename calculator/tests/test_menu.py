"""The terminal and the equation menu, driven by scripted input."""
from ..Equation import equationmenu
from ..Lexer_parser_interpreter import answer, history, menu, safety, settings, settings_menu

from .framework import test, known_failure, check

# The modules whose input() and print() calls a scripted session takes over.
_MODULES = (menu, safety, equationmenu, settings_menu)
_SETTING_NAMES = ("angle_unit", "number_format", "decimal_places", "debug", "FILE")


def session(*lines):
    """Type the lines into a fresh calculator and return everything it printed.
    
    A module's own "input" or "print" name is found before the built-in one, so
    setting them on a module redirects that module only. Everything is put back
    afterwards. Settings are kept away from the user's settings.cfg by pointing
    them at a file in a folder that does not exist.
    """
    remaining = list(lines)
    output = []

    def fake_input(prompt=""):
        output.append(prompt)
        if not remaining:
            raise EOFError  # the terminal loop treats this as "leave"
        return remaining.pop(0)

    def fake_print(*values, **_):
        output.append(" ".join(str(value) for value in values))

    saved = {name: getattr(settings, name) for name in _SETTING_NAMES}
    settings.angle_unit, settings.number_format = "degree", "auto"
    settings.decimal_places, settings.debug = 6, False
    settings.FILE = "no_such_folder_for_tests/settings.cfg"
    answer._last = None
    history._entries.clear()
    history._count = 0
    for module in _MODULES:
        module.input, module.print = fake_input, fake_print
    try:
        menu.RunTerminal("start")
    finally:
        for module in _MODULES:
            del module.input, module.print
        for name, value in saved.items():
            setattr(settings, name, value)
        answer._last = None
        history._entries.clear()
        history._count = 0
    return "\n".join(output)


def check_shows(output, *fragments):
    """Fail unless every fragment appears in the output."""
    for fragment in fragments:
        check(fragment in output, f"{fragment!r} not found in output:\n{output}")


@test
def calculate_ans_and_history():
    output = session("2+3", "ans*2", "history", "!1", "quit")
    check_shows(output, "1: 2+3 = 5", "2: ans*2 = 10", "Goodbye.")


@test
def errors_do_not_stop_the_calculator():
    check_shows(session("1/0", "2+2", "quit"), "Error:", "\n4\n", "Goodbye.")


@test
def help_lists_operations():
    check_shows(session("help", "help sqrt"), "Operations", "sqrt: 1 operand")


@test
def polynomial_menu():
    check_shows(session("M", "E", "P", "-4 0 1"), "x^2 - 4", "[-2.0, 2.0]")


@test
def simultaneous_menu():
    check_shows(session("M", "E", "S", "2", "2 1 5", "1 -1 1"), "x = 2, y = 1")


@test
def solven_menu():
    check_shows(session("M", "E", "N", "X^2=4"), "[-2, 2.0]")


@test
def menu_rejects_bad_entries():
    check_shows(session("M", "E", "P", "a b"), "Invalid polynomial")
    check_shows(session("M", "E", "S", "9"), "between 1 and 6")


# --- Known bugs -----------------------------------------------------------

@test
@known_failure("decimals are solved as their binary approximations")
def dependent_decimal_equations():
    output = session("M", "E", "S", "2", "0.1 0.2 0.3", "0.3 0.6 0.9")
    check_shows(output, "infinitely many")
