from . import *
from .polynomial import Polynomial

def initialise(angleUnit, generation):
    print("EQUATIONS:\n----------\n")
    uinput = input("Enter S for simultaneous solver, P for polynomial solver or N for SolveN: ")
    if uinput.upper() == 'N': #solveN
        expr = input("Enter the expression that you would like to solve for. It must have a variable, X, in it: ")
        solver = SolveN(expr, angleUnit, generation, 3)
        print(solver.SolveN())
    elif uinput.upper() == 'P': # polynomial solver
        coefficients = input("Enter the coefficients of the polynomial (separated by spaces), constant term first: ").split()
        polynomial = Polynomial(coefficients)
        print(polynomial.solve())