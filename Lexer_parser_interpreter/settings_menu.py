from . import settings

def DisplaySettingsMenu(mode):
    print('   SETTINGS\n--------------')
    print("Current angle unit: ", settings.angle_unit)
    print("Current numerical mode: ", mode)

    changeInput = input("Enter 0 to do nothing, 1 to change the angle unit, 2 to change the numerical mode: ").strip()
    if changeInput == '1':
        unit = input("Enter the new angle unit (radian or degree): ")
        try:
            settings.set_angle_unit(unit)
        except ValueError as error:
            print(error)
    elif changeInput == '2':
        complexMode = input("Enter 'complex' for complex mode: ")
        if complexMode.strip().upper() == 'COMPLEX':
            mode = 'complex'
            
    return mode