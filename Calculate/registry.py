class OperationRegistry:
    def __init__(self):
        self.operations = {}

    def register(self, name, description="", arity=None):
        def decorator(func):
            if name in self.operations:
                raise ValueError(
                    f"Operation '{name}' already registered"
                )
            self.operations[name] = Operation(
                name, func, description, arity
            )
            return func
        return decorator

    def get(self, name):
        if name not in self.operations:
            raise ValueError(f"Unknown operation '{name}'")
        return self.operations[name]

    def execute(self, name, *operands):
        return self.get(name).execute(*operands)

    def list_operations(self):
        return list(self.operations.values())

class Operation:
    def __init__(self, name, function, description="", arity=None):
        self.name = name
        self.function = function
        self.description = description
        self.arity = arity

    def execute(self, *operands):
        if self.arity is not None and len(operands) != self.arity:
            raise ValueError(
                f"{self.name} expects {self.arity} operands, "
                f"got {len(operands)}"
            )
        return self.function(*operands)

REGISTRY = OperationRegistry()