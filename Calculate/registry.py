OPERATIONS = {}

def register(name):
    def decorator(func):
        if name in OPERATIONS:
            raise ValueError(f"Operation '{name}' already registered")
        
        OPERATIONS[name] = func
        return func
    return decorator

def execute(name, *operands):
    operation = OPERATIONS.get(name)

    if operation is None:
        raise ValueError(f"Unknown operation '{name}'")

    return operation(*operands)