from .registry import REGISTRY
from .validation import *

class Complex:
    def __init__(self, re: int | float, im: int | float):
        self.Re = re
        self.Im = im

    def display_value(self) -> str:
        """Return the value of the number as a string in the form
        a + bi, a = real part, b = imaginary part, for display 
        purposes."""
        return f"{self.Re} + {self.Im}i"

@REGISTRY.register("complex_conjugate", "The complex conjugate", 1)
def complex_conjugate(x: Complex) -> Complex:
    # Need to validate x is of type Complex.
    result = Complex(x.Re, -x.Im)
    return result

@REGISTRY.register("complex_add", "Complex addition", 2)
def complex_add(x: Complex, y: Complex) -> Complex:
    # Need to check x and y are of type Complex.
    result = Complex(x.Re + y.Re, x.Im + y.Im)
    return result

@REGISTRY.register("complex_subtract", "Complex subtraction", 2)
def complex_subtract(x: Complex, y: Complex) -> Complex:
    # Need validation.
    result = Complex(x.Re - y.Re, x.Im - y.Im)
    return result

@REGISTRY.register("complex_multiply", "Complex multiplication", 2)
def complex_multiply(x: Complex, y: Complex) -> Complex:
    # Need validation.
    result = Complex(x.Re * y.Re - x.Im * y.Im, x.Re * y.Im + x.Im * y.Re)
    return result

@REGISTRY.register("complex_divide", "Complex division", 2)
def complex_divide(x: Complex, y: Complex) -> Complex:
    # Need validation.
    result = Complex((x.Re * y.Re + x.Im * y.Im) / (y.Re ** 2 + y.Im ** 2), 
                     (x.Re * y.Re - x.Im * y.Im) / (y.Re ** 2 + y.Im ** 2))
    return result