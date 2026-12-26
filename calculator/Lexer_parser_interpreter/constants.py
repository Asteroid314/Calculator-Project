ARITHMETIC_OPERATORS = {'+' : 'PLUS', '-' : 'MINUS', '*' : 'MUL', '/' : 'DIV', '^' : 'POWER', '!' : 'FACT', '%' : 'MOD', '//' : 'DIVINT', ',' : 'COMMA', 'C' : 'CHOOSE', 'P' : 'PERM', '=' : 'ASSIGN'}
#Arithmetic operators: all the operators that do not involve passing arguments in brackets. Basically the non functions
FUNCTIONS_DICT = {'sin' : 'SIN', 'cos' : 'COS', 'tan' : 'TAN', 'sqrt' : 'SQRT', 'cbrt' : 'CBRT', 'arcsine' : 'ARCSINE', 'log' : 'LOG', 'lcm' : 'LCM', 'hcf' : 'HCF', 'random' : 'RANDOM', 'abs' : 'ABS', 'ln' : 'LN', 'floor' : 'FLOOR', 'ceil' : 'CEIL', 'conj' : 'CONJ', 're' : 'RE', 'im' : 'IM'}
CONSTANTS = {'pi' : 3.141592653589793, 'e' : 2.718281828459045}
#Constants: all the constant values that you would like to be able to directly use from the terminal, such as 'pi'

UNIT_CONVERSIONS = {("degree", "radian"): "rad_to_deg", ("gradian", "radian"): "rad_to_grad", ("radian", "degree"): "deg_to_rad", ("gradian", "degree"): "deg_to_grad", ("radian", "gradian"): "grad_to_rad", ("degree", "gradian"): "grad_to_deg"}

INTEGERS = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9']
BRACKETS = ['(', ')']
WHITELISTED = [' ']
ALPHABET = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z']
VARIABLES = {'X' : 0, 'Y' : 0, 'Z' : 0}
ALL_TOKENS = INTEGERS + BRACKETS + WHITELISTED + ALPHABET + ['X', 'Y', 'Z']

# Token types that can end a value. A '-' following one of these is subtraction.
ENDS_VALUE = ('INT', 'FLT', 'VAR', 'IMAG', 'RPAREN', 'FACT')
# Non-number token types that can start a value. One directly following a value
# implies multiplication: 2.5X, X(X-1), 2 (3), 3i
STARTS_VALUE = ('VAR', 'IMAG', 'FUNCTION', 'LPAREN')