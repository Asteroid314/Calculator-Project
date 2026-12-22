"""A very small test framework.

Write a test as a function and put @test above it:

    @test
    def adds_two_numbers():
        check_equal(1 + 1, 2)
        
For a bug that is not fixed yet, write the test with the CORRECT answer and add
@known_failure underneath @test. The run still passes while the bug exists, and
says so once the test starts passing.
"""

# Every test, in the order it was defined.
TESTS = []


class CheckFailed(Exception):
    """A check found something other than what was expected."""


def test(function):
    """Register a function as a test."""
    TESTS.append(function)
    return function


def known_failure(reason, error=CheckFailed):
    """Mark a test as failing because of a known bug.
    
    reason says what the bug is. error is the exception that the bug causes (CheckFailed
    means a wrong answer). A different exception is reported as a real failure, so
    a new problem cannot hide behind an old one.
    """
    def mark(function):
        function.known_reason = reason
        function.known_error = error
        return function
    return mark


# --- Checks ---------------------------------------------------------------

def check(condition, message="condition was false"):
    """Fail unless condition is true."""
    if not condition:
        raise CheckFailed(message)


def check_equal(actual, expected):
    """Fail unless actual == expected."""
    if actual != expected:
        raise CheckFailed(f"expected {expected!r}, got {actual!r}")


def check_close(actual, expected, tolerance=1e-9):
    """Fail unless two numbers, or two lists of numbers, agree to within tolerance.
    
    The tolerance is relative for numbers larger than 1 and absolute otherwise.
    """
    if isinstance(expected, list):
        if not isinstance(actual, list) or len(actual) != len(expected):
            raise CheckFailed(f"expected {expected!r}, got {actual!r}")
        for one, other in zip(actual, expected):
            check_close(one, other, tolerance)
    elif not abs(actual - expected) <= tolerance * max(1.0, abs(expected)):
        raise CheckFailed(f"expected about {expected!r}, got {actual!r}")


def check_raises(error, function, *arguments):
    """Call function(*arguments), fail unless it raises error, and return the exception."""
    try:
        result = function(*arguments)
    except error as raised:
        return raised
    raise CheckFailed(f"expected an exception, got {result!r}")


# --- Running --------------------------------------------------------------

def _describe(error):
    """The exception as text, with the file and line where it was raised."""
    place = error.__traceback__
    while place.tb_next is not None:
        place = place.tb_next
    file_name = place.tb_frame.f_code.co_filename
    return f"{type(error).__name__}: {error} ({file_name}, line {place.tb_lineno})"


def run():
    """Run every registered test, print a summary and return True if nothing failed."""
    passed, failures, known, fixed = 0, [], [], []
    for function in TESTS:
        name = f"{function.__module__}.{function.__name__}"
        reason = getattr(function, "known_reason", None)
        try:
            function()
        except Exception as error:  # Ctrl+C is not caught, so it still stops the run
            if reason is not None and isinstance(error, function.known_error):
                known.append(f"{name}: {reason}")
            else:
                failures.append(f"{name}\n      {_describe(error)}")
        else:
            if reason is None:
                passed += 1
            else:
                fixed.append(f"{name}: {reason}")

    for title, entries in (("Known failures", known),
                           ("Now passing (remove @known_failure)", fixed),
                           ("FAILURES", failures)):
        if entries:
            print(f"\n{title}:")
            for entry in entries:
                print("  " + entry)
    print(f"\n{len(TESTS)} tests: {passed} passed, {len(known)} known failures, "
          f"{len(fixed)} newly passing, {len(failures)} failed.")
    return not failures
