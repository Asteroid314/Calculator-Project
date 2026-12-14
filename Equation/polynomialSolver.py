from Calculate.roots import _sqrt
from Calculate.constants import INF

class Polynomial:
    def __init__(self, deg, coeff=None):
        self.degree = deg
        if coeff == None:
            coeff = [1] * (self.degree + 1)
        self.coefficients = coeff
        self.validate()

    def solve(self):
        solver = PolynomialSolver(self.degree, self.coefficients)
        return solver.solve()

    def display(self):
        output = f"{self.coefficients[0]}"        
        for index in range(1, self.degree + 1):
            output += f" + {self.coefficients[index]}x^{index}"
        return output

    def validate(self):
        """Raise TypeError/ValueError unless polynomial is valid.
        
        Requires: coefficients is a non-empty list of finite real
        numbers (constant term first); degree is an int with
        0 <= degree <= 6 and len(coefficients) == degree + 1;
        the leading coefficient is non-zero, except for the zero
        polynomial which has degree 0. Returns None.
        """
        coefficients = self.coefficients
        degree = self.degree

        if not isinstance(coefficients, list):
            raise TypeError("coefficients must be a list")
        if len(coefficients) == 0:
            raise ValueError("coefficients cannot be empty")

        if isinstance(degree, bool) or not isinstance(degree, int):
            raise TypeError("degree must be an integer")
        if degree < 0:
            raise ValueError("degree cannot be negative")
        if degree > 6:
            raise ValueError("degree cannot exceed 6")
        if len(coefficients) != degree + 1:
            raise ValueError(
                f"degree {degree} needs {degree + 1} coefficients, "
                f"got {len(coefficients)}"
            )

        for i, c in enumerate(coefficients):
            if isinstance(c, bool) or not isinstance(c, (int, float)):
                raise TypeError(f"coefficient {i} must be a real number")
            try:
                f = float(c)
            except OverflowError:
                raise ValueError(f"coefficient {i} is too large") from None
            if not -INF < f < INF:
                raise ValueError(f"coefficient {i} must be finite")

        if degree > 0 and coefficients [-1] == 0:
            raise ValueError("leading coefficient cannot be zero")
        

class PolynomialSolver:
    def __init__(self, degree, coefficients):
        self.degree = degree
        self.coefficients = coefficients

    def solve_main(self):
        match self.degree:
            case 1: return self.solve_linear()
            case 2: return self.solve_quadratic()
            case 3: return self.solve_cubic()
            case 4: return self.solve_quartic()
            case 5: return self.solve_quintic()
            case 6: return self.solve_sextic()
            case _: raise NotImplementedError(
                f"Solution of polynomials of degree {self.degree}"
                f" has not yet been implemented."
            )

    def solve_linear(self):
        return [- self.coefficients[1] / self.coefficients[0]]

    def solve_quadratic(self):
        c, b, a = self.coefficients[0], self.coefficients[1], self.coefficients[2]
        discriminant = b ** 2 - 4 * a * c
        if discriminant < 0:
            return [None, None]
        elif discriminant == 0:
            result = - b / (2 * a)
            return [result, result]
        else:
            result0 = (- b + _sqrt(discriminant)) / (2 * a)
            result1 = (- b - _sqrt(discriminant)) / (2 * a)
            return [result0, result1]

    def solve_cubic(self):
        pass

    def solve_quartic(self):
        pass

    def solve_quintic(self):
        pass

    def solve_sextic(self):
        pass
