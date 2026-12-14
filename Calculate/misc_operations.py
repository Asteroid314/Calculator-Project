from .registry import REGISTRY
from .validation import *
from .roots import *

@REGISTRY.register("floor", "Floor", 1)
def floor(x):
    """Largest integer <= x."""
    x = check_real(x)
    if isinstance(x, int):
        return x
    t = int(x)                     # Truncates towards zero
    return t - 1 if x < t else t   # x < t only for negative non-integer x

@REGISTRY.register("ceil", "Ceiling", 1)
def ceil(x):
    """Smallest integer >= x."""
    x = check_real(x)
    if isinstance(x, int):
        return x
    t = int(x)
    return t + 1 if x > t else t   # x > t only for positive non-integer x

@REGISTRY.register("absolute", "Absolute value", 1)
def absolute(x):
    """|x|. Infinity is allowed (|+-inf| = inf); NaN is rejected."""
    x = check_real(x, allow_inf=True)
    if isinstance(x, int):
        return -x if x < 0 else x
    return x if x > 0.0 else 0.0 - x  # 0.0 - (-0.0) == +0.0, so -0.0 becomes +0.0

@REGISTRY.register("generate_prime", "Generates the nth prime number", 1)
def generate_next_prime(starter=2): #the starter argument means that you don't have to iterate over known primes again, just set your starter
    if isinstance(starter, int) and starter > 2:
        newStarter = starter
        prime = False
        while not prime:
            prime = True
            for num in range(newStarter, int(sqrt(newStarter))+1):
                if newStarter % num:
                    prime = False
            if prime: return newStarter
    raise ValueError("Invalid starter")
        

@REGISTRY.register("prime_factorisation", "Prime factorisation", 1)
def prime_factorisation(x):
    pass

@REGISTRY.register("lcm", "Lowest common multiple", (1, None))
def lcm(*operands):
    pass

@REGISTRY.register("hcf", "Highest common factor", (1, None))
def hcf(*operands):
    pass