class UnknownOperationError(ValueError):
    """No operation is registered under the requested name."""

class OperandCountError(ValueError):
    """An operation was called with the wrong number of operands."""

class Operation:
    """A named function with metadata.
    
    arity may be:
      None: any number of operands
      n: exactly n operands
      (lo, hi): between lo and hi operands; hi may be None for "no upper limit"
    """

    __slots__ = ("name", "function", "description", "arity", 
                 "min_operands", "max_operands")
    
    def __init__(self, name, function, description="", arity=None):
        self.name = name
        self.function = function
        # Use first line of docstring if no description given
        if not description and function.__doc__:
            description = function.__doc__.strip().splitlines()[0]
        self.description = description
        self.arity = arity
        self.min_operands, self.max_operands = self._bounds(arity)

    @staticmethod
    def _bounds(arity):
        if arity is None:
            return 0, None
        if isinstance(arity, tuple):
            if len(arity) != 2:
                raise ValueError("arity tuple must be (min, max)")
            lo, hi = arity
        else:
            lo = hi = arity
        ok_lo = isinstance(lo, int) and not isinstance(lo, bool) and lo >= 0
        ok_hi = hi is None or (isinstance(hi, int) and not isinstance(hi, bool)
                               and hi >= (lo if ok_lo else 0))
        if not (ok_lo and ok_hi):
            raise ValueError(f"invalid arity {arity!r}")
        return lo, hi

    def execute(self, *operands):
        n = len(operands)
        if n < self.min_operands or (self.max_operands is not None
                                     and n > self.max_operands):
            raise OperandCountError(
                f"{self.name} expects {self._expected()}, got {n}")
        return self.function(*operands)

    def _expected(self):
        lo, hi = self.min_operands, self.max_operands
        if lo == 0 and hi is None:
            return "any number of operands"
        word = lambda k: f"{k} operand" + ("" if k == 1 else "s")
        if hi is None:
            return f"at least {word(lo)}"
        if lo == hi:
            return word(lo)
        return f"{lo} to {hi} operands"

    def __repr__(self):
        return f"Operation({self.name!r}, arity={self.arity!r})"

class OperationRegistry:
    def __init__(self):
        self._operations = {}

    def register(self, name, description="", arity=None):
        if not isinstance(name, str) or not name.strip():
            raise ValueError("operation name must be a non-empty string")
        if name in self._operations:
            raise ValueError(f"Operation '{name}' already registered")
        Operation._bounds(arity)

        def decorator(func):
            if not callable(func):
                raise TypeError(f"cannot register {func!r}: not callable")
            self._operations[name] = Operation(name, func, description, arity)
            return func
        return decorator

    def get(self, name):
        try:
            return self._operations[name]
        except (KeyError, TypeError):
            raise UnknownOperationError(f"Unknown operation {name!r}") from None

    def execute(self, name, *operands):
        return self.get(name).execute(*operands)

    def list_operations(self):
        return list(self._operations.values())

    def names(self):
        return sorted(self._operations)

    def help(self, name=None):
        """Text for the help command: every operation, or the details of one."""
        if not self._operations:
            return "No operations are registered."
        if name is None or not name.strip():
            ops = self.list_operations()
            ops.sort(key=lambda op: op.name)
            width = max(len(op.name) for op in ops)
            counts = [op._expected() for op in ops]
            cwidth = max(len(c) for c in counts)
            lines = ["Operations (type help <name> for details):"]
            for op, count in zip(ops, counts):
                lines.append(f"  {op.name:<{width}}  {count:<{cwidth}}  {op.description or '(no description)'}")
            return "\n".join(lines)
        name = name.strip()
        if name not in self._operations: # Accept any capitalisation
            name = next((n for n in self._operations if n.lower() == name.lower()), name)
        if name not in self._operations:
            near = [n for n in self.names() if name.lower() in n.lower() or n.lower() in name.lower()]
            hint = "Did you mean: " + ", ".join(near) + "?" if near else "Type help to list the operations."
            return f"Unknown operation {name!r}. {hint}"
        op = self._operations[name]
        lines = [f"{op.name}: {op._expected()}", f"  {op.description or '(no description)'}"]
        extra = [line.strip() for line in (op.function.__doc__ or "").strip().splitlines()]
        if extra and extra[0] == op.description:
            extra = extra[1:]
        lines.extend("  " + line if line else "" for line in extra)
        return "\n".join(lines).rstrip()

    def __contains__(self, name):
        return name in self._operations

    def __len__(self):
        return len(self._operations)

REGISTRY = OperationRegistry()
register = REGISTRY.register