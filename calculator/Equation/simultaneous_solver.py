from .errors import *
from ..Calculate.rational import Rational, _gcd
from ..Lexer_parser_interpreter import display

class LinearSystem:
    """Simultaneous linear equations with up to MAX_UNKNOWNS unknowns.
    
    rows[i] is equation i: its coefficients followed by its constant, so
        LinearSystem([[2, 1, 5], 
                     [1, -1, 1]])
    means 2x + y = 5 and x - y = 1. There must be as many equations as unknowns.
    """

    __slots__ = ("rows", "size")
    MAX_UNKNOWNS = 6

    def __init__(self, rows):
        self.rows = rows
        self.size = len(rows) if isinstance(rows, (list, tuple)) else None
        self.validate()
        self.rows = tuple(tuple(row) for row in rows)

    def validate(self):
        """Raise TypeError/ValueError unless rows describe n equations in n unknowns,
        1 <= n <= MAX_UNKNOWNS, with every number a finite real. Returns None."""
        rows = self.rows
        if not isinstance(rows, (list, tuple)):
            raise TypeError("rows must be a list or tuple of equations")
        n = len(rows)
        if n == 0:
            raise ValueError("there must be at least one equation")
        if n > self.MAX_UNKNOWNS:
            raise ValueError(f"at most {self.MAX_UNKNOWNS} unknowns are supported, got {n}")
        for i, row in enumerate(rows):
            if not isinstance(row, (list, tuple)):
                raise TypeError(f"equation {i + 1} must be a list or tuple")
            if len(row) != n + 1:
                raise ValueError(
                    f"{n} unknowns need {n + 1} numbers per equation "
                    f"(coefficients, then the constant); equation {i + 1} has {len(row)}")
            for j, v in enumerate(row):
                if isinstance(v, bool) or not isinstance(v, (int, float, Rational)):
                    raise TypeError(f"equation {i + 1}, entry {j + 1} must be a real number")
                try:
                    f = float(v)
                except OverflowError:
                    raise ValueError(f"equation {i + 1}, entry {j + 1} is too large") from None
                if f - f != 0.0:
                    raise ValueError(f"equation {i + 1}, entry {j + 1} must be finite")

    def solve(self) -> list:
        """The unique solution as a list (x first).
        
        The answers are exact Rationals if any entry is a Rational, otherwise floats.
        Raises NoSolutionError if the equations contradict each other and
        InfiniteSolutionsError if they leave some unknown free.
        Raises OverflowError if an answer is too large for a float.
        """
        n = self.size
        M = []
        for row in self.rows:
            ratios = [v.as_integer_ratio() for v in row]
            den = 1
            for _, d in ratios: # Lowest common multiple of the denominators
                den = den // _gcd(den, d) * d
            M.append([num * (den // d) for num, d in ratios])

        rank, previous = 0, 1
        for c in range(n):
            p = next((i for i in range(rank, n) if M[i][c] != 0), None)
            if p is None:
                continue
            M[rank], M[p] = M[p], M[rank]
            pivot = M[rank][c]
            for i in range(rank + 1, n):
                factor = M[i][c]
                for j in range(c + 1, n + 1):
                    M[i][j] = (pivot * M[i][j] - factor * M[rank][j]) // previous
                M[i][c] = 0
            previous = pivot
            rank += 1

        if any(M[i][n] != 0 for i in range(rank, n)):
            raise NoSolutionError("the equations contradict each other: no solution")
        if rank < n:
            raise InfiniteSolutionsError(
                f"the equations are dependent: infinitely many solutions "
                f"({n - rank} unknown{'s' if n - rank > 1 else ''} left free)", n - rank)

        D = M[n - 1][n - 1]
        N = [0] * n
        for i in range(n - 1, -1, -1):
            total = M[i][n] * D
            for j in range(i + 1, n):
                total -= M[i][j] * N[j]
            N[i] = total // M[i][i]
        exact = any(isinstance(v, Rational) for row in self.rows for v in row)
        try:
            floats = [v / D + 0.0 for v in N] # Also checks that every answer is in range
            return [Rational(v, D) for v in N] if exact else floats
        except OverflowError:
            raise OverflowError("a solution is too large for a float") from None

    @property
    def names(self):
        return ("x", "y", "z")[:self.size] if self.size <= 3 else tuple(f"x{i + 1}" for i in range(self.size))

    @staticmethod
    def _num(v) -> str:
        """A number as it appears in a printed equation."""
        if isinstance(v, Rational) and v.denominator != 1:
            return v.coefficient_text()
        f = float(v)
        return str(int(f)) if abs(f) < 1e15 and f == int(f) else repr(f)

    def __str__(self):
        """One equation per line, e.g. '2x + y = 5'."""
        lines = []
        for row in self.rows:
            text = ""
            for coefficient, name in zip(row, self.names):
                if coefficient == 0:
                    continue
                mag = self._num(abs(coefficient))
                if "/" in mag: # Brackets keep (1/3)x from reading as 1/(3x)
                    mag = f"({mag})"
                body = name if mag == "1" else mag + name
                if text:
                    text += (" - " if coefficient < 0 else " + ") + body
                else:
                    text = ("-" if coefficient < 0 else "") + body
            lines.append(f"{text or '0'} = {self._num(row[-1])}")
        return "\n".join(lines)

    def format_solution(self, solution: list) -> str:
        """e.g. 'x = 2, y = 1', following the number format setting."""
        def text(v) -> str:
            # Whole floats print without '.0'; display handles everything else
            if not isinstance(v, Rational) and abs(v) < 1e15 and float(v).is_integer():
                return self._num(v)
            return display.format_number(v)

        return ", ".join(f"{name} = {text(v)}" for name, v in zip(self.names, solution))

    def __repr__(self):
        return f"LinearSystem({[list(r) for r in self.rows]!r})"

    def __eq__(self, other):
        return self.rows == other.rows if isinstance(other, LinearSystem) else NotImplemented

    def __hash__(self):
        return hash(self.rows)