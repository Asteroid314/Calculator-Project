class MalformationError(Exception):
    '''General error where expression is malformed in some way and cannot be operated on'''
    
class UndefinedError(Exception):
    '''A variable has been undefined and another process attempted to be use it'''
    
class NoSolutionError(ValueError):
    """The equations contradict each other."""

class InfiniteSolutionsError(ValueError):
    """The equations do not pin down every unknown; free_variables says how many are left free."""

    def __init__(self, message, free_variables):
        super().__init__(message)
        self.free_variables = free_variables