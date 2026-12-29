"""Format AE views and panels from the original subject and event counts."""

from fractions import Fraction

from .view import ViewError


def validate_format(fmt: dict) -> None:
    allowed = {"digits", "zero", "percent_sign", "header", "thousands"}
    if not isinstance(fmt, dict) or set(fmt) - allowed:
        raise ViewError("Unknown AE format option")
    if not isinstance(fmt.get("thousands", False), bool):
        raise ViewError("Expected a boolean thousands")
    if not isinstance(fmt.get("percent_sign", False), bool):
        raise ViewError("Expected a boolean percent_sign")
    if fmt.get("header", "parentheses") not in ("parentheses", "plain"):
        raise ViewError("Expected parentheses or plain for the denominator header")
    digits = fmt.get("digits", 1)
    if type(digits) is not int or not 0 <= digits <= 3:
        raise ViewError("Expected an integer from 0 to 3 for percent digits")
    if fmt.get("zero", "count") not in ("count", "percent"):
        raise ViewError("Expected count or percent for zero subjects")


def format_number(value: int | Fraction, digits: int, fmt: dict) -> str:
    """Format a nonnegative rational, including carries across group boundaries."""
    if (type(value) not in (int, Fraction) or value < 0 or type(digits) is not int
            or not 0 <= digits <= 9):
        raise ViewError("Expected a nonnegative rational and valid precision")
    scale = 10 ** digits
    units, rem = divmod(value.numerator * scale, value.denominator)
    whole, fraction = divmod(units + (2 * rem >= value.denominator), scale)
    text = f"{whole:,}" if fmt.get("thousands") else str(whole)
    return f"{text}.{fraction:0{digits}d}" if digits else text


def format_header(total: int, fmt: dict) -> str:
    n = format_number(total, 0, fmt)
    return f"N={n}" if fmt.get("header") == "plain" else f"(N={n})"


def format_cell(n: int, total: int, fmt: dict, events: int | None = None) -> str:
    """Round once, half up. An empty population has no defined percentage."""
    validate_format(fmt)
    if type(n) is not int or type(total) is not int or not 0 <= n <= total:
        raise ViewError("Expected integer subject counts within the population")
    text = format_number(n, 0, fmt)
    if total and (n or fmt.get("zero") == "percent"):
        digits = fmt.get("digits", 1)
        percent = format_number(Fraction(100 * n, total), digits, fmt)
        sign = "%" if fmt.get("percent_sign") else ""
        text += f" ({percent}{sign})"
    if events is not None:
        if type(events) is not int or events < n or (n == 0 and events != 0):
            raise ViewError("Event count inconsistent with subject count")
        text += " " + format_number(events, 0, fmt)
    return text
