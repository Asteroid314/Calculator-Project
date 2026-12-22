"""Entry point for: python -m calculator.tests"""
from .framework import run

# Importing a test file registers its tests, so a new test file must be listed here.
from . import test_calculation
from . import test_polynomial
from . import test_rational
from . import test_simultaneous
from . import test_solven
from . import test_menu

# Exit status 0 means success and 1 means at least one failure.
raise SystemExit(0 if run() else 1)
