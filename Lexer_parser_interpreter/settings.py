angle_unit = "degree"

def set_angle_unit(unit):
    """Set the angle unit."""
    global angle_unit
    unit = unit.strip().lower()
    if unit not in ("radian", "degree", "gradian"):
        raise ValueError(f"unknown angle unit {unit!r}")
    angle_unit = unit