from . import settings

def DisplaySettingsMenu(mode):
    """Show and change the settings. Returns the (possibly new) numerical mode."""
    print('   SETTINGS\n--------------')
    print("Current angle unit:", settings.angle_unit)
    print("Current numerical mode:", mode)
    print("Current number format:", settings.number_format)
    print("Current decimal places:", settings.decimal_places, "(used by fixed and scientific)")
    print("Current debug mode:", "on" if settings.debug else "off")

    changeInput = input("Enter 0 to do nothing, 1 to change the angle unit, 2 to change the numerical mode, "
                        "3 to change the number format, 4 to change the decimal places, "
                        "5 to turn debug mode on or off: ").strip()
    if changeInput == '1':
        unit = input("Enter the new angle unit (radian, degree or gradian): ")
        try:
            settings.set_angle_unit(unit)
            settings.save()
        except ValueError as error:
            print(error)
    elif changeInput == '2':
        newMode = input("Enter 'normal' or 'complex': ").strip().lower()
        if newMode in ('normal', 'complex'):
            mode = newMode
        else:
            print("the numerical mode must be 'normal' or 'complex'")
    elif changeInput == '3':
        name = input("Enter the new number format (auto, fixed or scientific):")
        try:
            settings.set_number_format(name)
            settings.save()
        except ValueError as error:
            print(error)
    elif changeInput == '4':
        places = input("Enter the number of decimal places (0 to " + str(settings.MAX_DECIMAL_PLACES) + "): ")
        try:
            settings.set_decimal_places(places)
            if settings.number_format == "auto":
                settings.set_number_format("fixed")
                print("Number format changed to fixed so the decimal places apply.")
                settings.save()
        except ValueError as error:
            print(error)
    elif changeInput == '5':
        try:
            settings.set_debug(input("Enter 'on' or 'off': "))
            settings.save()
        except ValueError as error:
            print(error)
    return mode