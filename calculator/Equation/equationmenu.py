from . import *
from .polynomial import Polynomial
from .simultaneous_solver import LinearSystem
from ..Calculate.rational import Rational
from ..Lexer_parser_interpreter import display

def initialise(angleUnit, generation):
    print("EQUATIONS:\n----------\n")
    uinput = input("Enter S for simultaneous solver, P for polynomial solver or N for SolveN: ")
    if uinput.upper() == 'N': #solveN
        expr = input("Enter the expression that you would like to solve for. It must have a variable, X, in it: ")
        solver = SolveN(expr, angleUnit, generation, 3)
        print(solver.SolveN())
    elif uinput.upper() == 'P': # polynomial solver
        polynomial = ReadPolynomial()
        if polynomial is not None:
            print(polynomial)
            try:
                print(display.format_number(polynomial.solve()))
            except OverflowError as error:
                print(error)
    elif uinput.upper() == 'S': # simultaneous solver
        system = ReadSimultaneousSystem()
        if system is not None:
            print(system)
            try:
                print(system.format_solution(system.solve()))
            except (ValueError, OverflowError) as error:
                print(error)

def ReadPolynomial():
    """Ask for the coefficients, constant term first. Returns a Polynomial, or None if invalid."""
    tokens = input("Enter the coefficients of the polynomial (separated by spaces), constant term first: ").split()
    try:
        coefficients = [Rational.parse(t) for t in tokens]
        return Polynomial(coefficients)
    except (ValueError, TypeError, OverflowError) as error:
        print("Invalid polynomial: " + str(error))
        return None

def ReadSimultaneousSystem():
    """Ask for the number of unknowns and then each equation. Returns a LinearSystem,
    or None if the number of unknowns was not valid."""
    try:
        n = int(input("Enter the number of unknowns (1 to " + str(LinearSystem.MAX_UNKNOWNS) + "): "))
    except ValueError:
        print("The number of unknowns must be a whole number.")
        return None
    if not 1 <= n <= LinearSystem.MAX_UNKNOWNS:
        print("The number of unknowns must be between 1 and " + str(LinearSystem.MAX_UNKNOWNS) + ".")
        return None
    rows = []
    while len(rows) < n:
        tokens = input("Equation " + str(len(rows) + 1) + " of " + str(n) + ": enter its " + str(n)
                       + " coefficients then the constant, separated by spaces: ").split()
        if len(tokens) != n + 1:
            print("Please enter exactly " + str(n + 1) + " numbers.")
            continue
        try:
            row = [Rational.parse(t) for t in tokens]
            for value in row:
                float(value) # Raises OverflowError if thw value is beyond float range
        except (ValueError, OverflowError):
            print("Every entry must be a finite number.")
            continue
        rows.append(row)
    return LinearSystem(rows)