from . import *

def initialise(angleUnit, generation):
    print("EQUATIONS:\n----------\n")
    uinput = input("Enter S for simultaneous solver or N for SolveN: ")
    if uinput.upper() == 'N': #solveN
        expr = input("Enter the expression that you would like to solve for. It must have a variable, X, in it: ")
        print(solveN(expr, angleUnit, generation))