# C.L.I.V.E Calculator

Calculation Logic and Intelligent Value Engine: terminal calculator including lexer and parser. No imports!

## Run

From this folder:

    python -m calculator

## Commands

| Type | Does |
|---|---|
| an expression | calculates it |
| `ans` | the previous result |
| `history` | lists last 50 calculations; `!n` runs entry `n` again |
| `help` | lists every operation or describes one |
| `M` | menu: `C` continue, `S` settings, `E` equation solvers, `G` graphing |
| `quit` or `exit` | leaves the calculator | 

## Expressions

- Operators: `+ - * / ^ ! % //`, plus brackets
- Combinations and permutations: `5C2`, `5P2`
- Constants: `pi`, `e`
- Variable: `X = 5` or `5 = X` stores a value
- Implicit multiplication
- Functions (always with brackets):

| Function | Meaning |
|---|---|
| `sin(x)` `cos(x)` `tan(x)` `arcsine(x)` | trig |
| `sqrt(x)` `cbrt(x)` `abs(x)` `floor(x)` `ceil(x)` | |
| `ln(x)` or `log(x)` | natural log |
| `log(base, x)` | log to any base |
| `hcf(a,b,...)` `lcm(a,b,...)` | highest common factor, lowest common multiple |
| `random(n)` | whole number from 0 to n-1 |

Numbers are typed in plain form (not standard form).

## Settings (`M`, then `S`)

- Angle unit: degree (default), radian or gradian
- Number format: auto, fixed or scientific
- Decimal places (0 to 15). Setting this while on auto switches to fixed
- Debug mode: shows full error trace when something goes wrong
- Numerical mode: normal (default) or complex. It is not saved between runs.

## Equation solvers (`M`, then `E`)

- `P`: polynomial up to degree 4. Enter the coefficients constant term first.
- `S`: simultaneous equations, up to 6 unknowns. Enter each equation's coefficients, then its constant.
- `N`: solves any expression in `X`, written with an `=`.

## Graphing

Not working yet.

## Layout

| Folder | Contents |
|---|---|
| `calculator/Lexer_parser_interpreter/` | the terminal loop, lexer, parser, settings, `ans`, history |
| `calculator/Calculate/` | maths functions, registered by name in `registry.py` |
| `calculator/Equation/` | equation solvers |
| `calculator/Graphing/` | graphing (unfinished) |
| `calculator/tests/` | tests |

## Tests

From this folder:

    python -m calculator.tests

A test marked `@known_failure` states the correct answer for a bug that is not fixed yet. It does not
make the run fail. Once the run reports it as newly passing, remove the mark. To add a test file, also list it in `calculator/tests/__main__.py`.