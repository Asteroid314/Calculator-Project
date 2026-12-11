from .errors import *

def DisplaySettingsMenu(angleUnit, mode):
    print('   SETTINGS\n--------------')
    print("Current angle unit: ", angleUnit)
    print("Current numerical mode: ", mode)

    changeInput = input("Enter 0 to do nothing, enter 1 to change the angle unit, enter 2 to change the numerical mode")
    if changeInput == '1':
        angle = input("Enter the new angle unit: ")
        if angle.upper() == 'RADIAN':
            angleUnit = 'radian'
        elif angle.upper() == 'DEGREE':
            angleUnit = 'degree'
        elif angle.upper() == 'GRADIAN':
            angleUnit = 'gradian'
        else:
            raise InvalidExpressionError("The new angle unit you entered was incorrect.")
    elif changeInput == '2':
        complexMode = input("Enter 'complex' for complex mode: ")
        if complexMode.upper() == 'COMPLEX':
            mode = 'complex'
            
    return angleUnit, mode