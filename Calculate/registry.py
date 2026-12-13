class OperationRegistry:
    def __init__(self):
        self.operations = {}

    # Adds an operation to the register
    def register(self, name, description="", arity=None):
        def decorator(func):
            # Reject duplicate operations
            if name in self.operations:
                raise ValueError(
                    f"Operation '{name}' already registered"
                )
            
            self.operations[name] = Operation(
                name, func, description, arity
            )
            return func
        return decorator

    # Attempts to find operation associated with name
    def get(self, name):
        if name not in self.operations:
            raise ValueError(f"Unknown operation '{name}'")
        return self.operations[name]

    # Calls function associated with operation on operands
    def execute(self, name, *operands):
        return self.get(name).execute(*operands)

    # Provides list of registered operations
    def list_operations(self):
        return list(self.operations.values())

class Operation:
    def __init__(self, name, function, description="", arity=None):
        self.name = name
        self.function = function       # Name of associated function
        self.description = description
        self.arity = arity             # Expected operand count

    # Calls function associated with operation on operands
    def execute(self, *operands):
        # Reject unexpected operand count
        if self.arity is not None and len(operands) != self.arity:
            raise ValueError(
                f"{self.name} expects {self.arity} operands, "
                f"got {len(operands)}"
            )
        
        return self.function(*operands)

REGISTRY = OperationRegistry()