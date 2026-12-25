ARITHMETIC_OPERATORS = {'+' : 'PLUS', '-' : 'MINUS', '*' : 'MUL', '/' : 'DIV', '^' : 'POWER', '!' : 'FACT', '%' : 'MOD', '//' : 'DIVINT', ',' : 'COMMA'}
FUNCTIONS_DICT = {'sin' : 'SIN', 'cos' : 'COS', 'tan' : 'TAN', 'sqrt' : 'SQRT', 'cbrt' : 'CBRT', 'arcsine' : 'ARCSINE', 'C' : 'CHOOSE', 'P' : 'PERM', 'log' : 'LOG', 'lcm' : 'LCM', 'hcf' : 'HCF', 'random' : 'RANDOM', 'abs' : 'ABS', 'ln' : 'LN', 'floor' : 'FLOOR', 'ceil' : 'CEIL', 'conj' : 'CONJ', 're' : 'RE', 'im' : 'IM'}
CONSTANTS = {'pi' : 3.141592653589793, 'e' : 2.718281828459045}

UNIT_CONVERSIONS = {("degree", "radian"): "rad_to_deg", ("gradian", "radian"): "rad_to_grad", ("radian", "degree"): "deg_to_rad", ("gradian", "degree"): "deg_to_grad", ("radian", "gradian"): "grad_to_rad", ("degree", "gradian"): "grad_to_deg"}

INTEGERS = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9']
BRACKETS = ['(', ')']
WHITELISTED = [' ']
ALPHABET = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z']
VARIABLES = ['X', 'Y', 'Z']
ALL_TOKENS = INTEGERS + BRACKETS + WHITELISTED + ALPHABET + VARIABLES