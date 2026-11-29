from collections.abc import Callable, Generator
from typing import Any, NoReturn, cast

import pytest

from Graphing import grapher
from Lexer_parser_interpreter import lexer, parser
from Lexer_parser_interpreter.lexer import Token


def generator_to_function[TOut, TSend](
    f: Callable[[], Generator[TOut, TSend, NoReturn]],
) -> Callable[[TSend], TOut]:
    generator = f()
    next(generator)
    return lambda x: generator.send(x)


@generator_to_function
def my_run_terminal() -> Generator[Any, str, NoReturn]:
    myLexer = lexer.Lexer()  # cba to get better method
    myParser = parser.Parser()
    uinput = yield
    while True:
        if uinput == "M":  # a menu call has been made, no point to even start lexing
            menuInput = input(
                "You have entered the menu, type C to start calculating again, type G to enter graphing mode: "
            )
            if menuInput == "C":
                continue
            elif menuInput == "G":  # the user has entered graphing mode
                grapher.create_y_vals()
        else:
            myLexer.ResetInitialise(uinput, 0)
            lexedTokens = myLexer.ParseText()
            myParser.ResetParser(lexedTokens)
            parsedResult = myParser.AddSub()
            uinput = yield parsedResult

            # print(parsedResult.value)


@pytest.mark.parametrize(
    "input,output",
    [
        ("1", "1"),
        ("2", "2"),
        ("1+1", "2"),
        ("((X)+1)^2*((X)+2)^2*((X)+3)^2+((X)-1)^2*((X)-2)^2*((X)-3)^2", "72"),
    ],
)
def test_io_integration_test(input: str, output: str):
    _output = cast(Token, my_run_terminal(input))  # seems to be correct
    assert str(_output.value) == output


@pytest.mark.xfail
def test_sin_30_fails():
    my_run_terminal("sin(30)")
