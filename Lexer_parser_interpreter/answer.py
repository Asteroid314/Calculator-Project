_last = None


def store_result(value):
    """Remember value as ans if it is a finite real number; anything else (an error, text, 
    a complex number, nan, infinity) leaves the previous ans in place."""
    global _last
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return
    if isinstance(value, float) and value - value != 0.0:
        return
    _last = value

def _plain(x):
    """x as text with no exponent."""
    if isinstance(x, int):
        return str(x)
    s = repr(x)
    if "e" not in s:
        return s
    mantissa, exponent = s.split("e")
    sign = "-" if mantissa.startswith("-") else ""
    whole, _, frac = mantissa.lstrip("-").partition(".")
    digits = whole + frac
    point = len(whole) + int(exponent)
    if point <= 0:
        return sign + "0." + "0" * -point + digits
    if point >= len(digits):
        return sign + digits + "0" * (point - len(digits)) + ".0"
    return sign + digits[:point] + "." + digits[point:]

def substitute_ans(text):
    """Replace each whole word "ans" (any capitalisation) in text by the previous result in 
    brackets. Raises ValueError if there is no previous result."""
    out, i, n = [], 0, len(text)
    while i < n:
        before_ok = i == 0 or not (text[i - 1].isalnum() or text[i - 1] == "_")
        after_ok = i + 3 >= n or not (text[i + 3].isalnum() or text[i + 3] == "_")
        if text[i:i + 3].lower() == "ans" and before_ok and after_ok:
            if _last is None:
                raise ValueError("there is no previous result yet")
            out.append("(" + _plain(_last) + ")")
            i += 3
        else:
            out.append(text[i])
            i += 1
    return "".join(out)