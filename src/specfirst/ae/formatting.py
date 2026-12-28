"""Format AE panel cells from the original subject and event counts."""

from .view import ViewError


def validate_format(fmt: dict) -> None:
    if not isinstance(fmt, dict) or set(fmt) - {"digits", "zero"}:
        raise ViewError("Expected a panel format with only digits and zero options")
    digits = fmt.get("digits", 1)
    if type(digits) is not int or not 0 <= digits <= 3:
        raise ViewError("Expected an integer from 0 to 3 for percent digits")
    if fmt.get("zero", "count") not in ("count", "percent"):
        raise ViewError("Expected count or percent for zero subjects")


def format_cell(n: int, total: int, fmt: dict, events: int | None = None) -> str:
    """Round once, half up. An empty population has no defined percentage."""
    validate_format(fmt)
    if type(n) is not int or type(total) is not int or not 0 <= n <= total:
        raise ViewError("Expected integer subject counts within the population")
    text = str(n)
    if total and (n or fmt.get("zero") == "percent"):
        digits = fmt.get("digits", 1)
        scale = 10 ** digits
        units, remainder = divmod(100 * n * scale, total)
        whole, fraction = divmod(units + (2 * remainder >= total), scale)
        percent = f"{whole}.{fraction:0{digits}d}" if digits else str(whole)
        text += f" ({percent})"
    if events is not None:
        if type(events) is not int or events < n or (n == 0 and events != 0):
            raise ViewError("Event count inconsistent with subject count")
        text += f" {events}"
    return text
