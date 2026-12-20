angle_unit = "degree"
number_format = "auto"
decimal_places = 6
debug = False
MAX_DECIMAL_PLACES = 15

def set_angle_unit(unit):
    """Set the angle unit."""
    global angle_unit
    unit = unit.strip().lower()
    if unit not in ("radian", "degree", "gradian"):
        raise ValueError(f"unknown angle unit {unit!r}")
    angle_unit = unit

def set_number_format(name):
    """Set how results are displayed: auto (as Python prints them), fixed or scientific."""
    global number_format
    name = name.strip().lower()
    if name not in ("auto", "fixed", "scientific"):
        raise ValueError(f"unknown number format {name!r}")
    number_format = name

def set_decimal_places(places):
    """Set the digits after the point."""
    global decimal_places
    if isinstance(places, str):
        try:
            places = int(places.strip())
        except ValueError:
            places = None
    if not isinstance(places, int) or isinstance(places, bool) or not 0 <= places <= MAX_DECIMAL_PLACES:
        raise ValueError(f"decimal places must be a whole number from 0 to {MAX_DECIMAL_PLACES}")
    decimal_places = places

def set_debug(text):
    """Turn debug mode on or off."""
    global debug
    text = text.strip().lower()
    if text not in ("on", "off"):
        raise ValueError("debug mode must be 'on' or 'off'")
    debug = text == "on"