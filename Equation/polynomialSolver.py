from Calculate.roots import _sqrt

class PolynomialError(ValueError):
    """The input polynomial equation is invalid."""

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
        # Need to complete this
        pass
            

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
