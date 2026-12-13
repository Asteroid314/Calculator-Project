OPERATIONS = {}

class Operation:
    def __init__(self, function:str, description:str="", arity:int=None):
        self.function = function
        self.description = description
        self.arity = arity

    def execute(self, *operands):
        if self.arity is not None and len(operands) != self.arity:
            raise ValueError(
                f"Expected {self.arity} operands, got {len(operands)}"
            )

        return self.function(*operands)

def register(name:str, description:str="", arity:int=None):
    def decorator(func):
        if name in OPERATIONS:
            raise ValueError(f"Operation '{name}' already registered")
        
        OPERATIONS[name] = Operation(func, description, arity)
        return func
    return decorator

def execute(name, *operands):
    operation = OPERATIONS.get(name)

    if operation is None:
        raise ValueError(f"Unknown operation '{name}'")

    return OPERATIONS[name].execute(*operands)