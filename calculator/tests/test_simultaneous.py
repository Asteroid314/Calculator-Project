"""Simultaneous linear equations. Each row is the coefficients, then the constant."""
from ..Equation.errors import NoSolutionError, InfiniteSolutionsError
from ..Equation.simultaneous_solver import LinearSystem

from .framework import test, check_equal, check_close, check_raises


@test
def one_solution():
    check_close(LinearSystem([[2, 1, 5], [1, -1, 1]]).solve(), [2, 1])
    check_close(LinearSystem([[4, 2]]).solve(), [0.5])
    check_close(LinearSystem([[0, 1, 2], [1, 0, 3]]).solve(), [3, 2])  # needs a row swap


@test
def six_unknowns():
    # Equation i says x1 + ... + x(i+1) = the sum of 1 to i+1, so x(n) = n.
    rows = [[1] * (i + 1) + [0] * (5 - i) + [(i + 1) * (i + 2) // 2] for i in range (6)]
    check_close(LinearSystem(rows).solve(), [1, 2, 3, 4, 5, 6])


@test
def no_solution():
    check_raises(NoSolutionError, LinearSystem([[1, 1, 1], [1, 1, 2]]).solve)


@test
def infinitely_many_solutions():
    error = check_raises(InfiniteSolutionsError, LinearSystem([[1, 1, 1], [2, 2, 2]]).solve)
    check_equal(error.free_variables, 1)


@test
def invalid_systems():
    check_raises(ValueError, LinearSystem, [])
    check_raises(ValueError, LinearSystem, [[1, 2, 3]])          # too many numbers
    check_raises(ValueError, LinearSystem, [[1, float("nan")]])
    check_raises(TypeError, LinearSystem, [[1, "2"]])
    check_raises(ValueError, LinearSystem, [[0] * 8 for _ in range(7)])  # 7 unknowns


@test
def printing():
    system = LinearSystem([[2, 1, 5], [1, -1, 1]])
    check_equal(str(system), "2x + y = 5\nx - y = 1")
    check_equal(system.format_solution([2.0, 1.0]), "x = 2, y = 1")
