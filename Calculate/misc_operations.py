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
    if isinstance(starter, int) and starter >= 2:
        newStarter = starter
        prime = False
        while not prime:
            prime = True
            for num in range(2, int(sqrt(newStarter))+1):
                print(num)
                if not newStarter % num:
                    prime = False
            if prime: return newStarter
            else: newStarter += 1
    raise ValueError("Invalid starter")
        

@REGISTRY.register("prime_factorisation", "Prime factorisation", 1)
def prime_factorisation(x): #returns a frequency dictionary of the prime factors. The output can be changed later
    factorisation_dict = {}
    next_prime_generated = generate_next_prime()
    if x == 1: return {1 : 1} #for the case of it being 1 to stop it being the same as if it were 0.
    while next_prime_generated <= x:
        if not x % next_prime_generated: #meaning it is divisible
            if next_prime_generated not in factorisation_dict:
                factorisation_dict[next_prime_generated] = 0
            x = x / next_prime_generated
            factorisation_dict[next_prime_generated] += 1
        else:
            starter = next_prime_generated + 1
            next_prime_generated = generate_next_prime(starter)
    return factorisation_dict

@REGISTRY.register("lcm", "Lowest common multiple", (1, None))
def lcm(*operands):
    pass

@REGISTRY.register("hcf", "Highest common factor", (1, None))
def hcf(*operands):
    if len(operands) == 1:
        return operands[0] #the highest common factor of something is itself
    else:
        #first create an array of all the operand dictionaries
        arr = [prime_factorisation(operand) for operand in operands]
        resultant_value = 0
        zeroth_arr : dict = arr[0].copy()
        for factors in arr[1:]: #use the 0th one to compare
            for prime in list(zeroth_arr.keys()):
                if prime in factors:
                    zeroth_arr[prime] = min(zeroth_arr[prime], factors[prime])
                else:
                    del zeroth_arr[prime]
        for factor, power in zeroth_arr.items():
            resultant_value += factor ** power
    return resultant_value