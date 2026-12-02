import math
import re


class SanitizationError(ValueError):
    """Raised when an input cell is unsafe or cannot be validated."""


FORMULA_PREFIXES = ("=", "+", "-")
SECRET = re.compile(r"(?:password|api[_ -]?key|secret|token)\s*[:=]", re.I)
CREATOR_ID = re.compile(r"^CR-\d{4,6}$")


def safe_cell(value: object, *, max_length: int = 300) -> str:
    text = str(value).strip()
    if not text or len(text) > max_length or any(ord(c) < 32 and c not in "\t" for c in text):
        raise SanitizationError("invalid cell value")
    if text.startswith(FORMULA_PREFIXES):
        raise SanitizationError("formula-like cell rejected")
    if SECRET.search(text):
        raise SanitizationError("possible secret rejected")
    return text


def safe_id(value: object) -> str:
    text = str(value).strip()
    if not CREATOR_ID.fullmatch(text):
        raise SanitizationError("unsafe creator id")
    return text


def valid_metric(value: object, *, minimum: float = 0, maximum: float = math.inf) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise SanitizationError("metric must be numeric") from exc
    if not math.isfinite(number) or not minimum <= number <= maximum:
        raise SanitizationError("metric outside allowed range")
    return number


def redact_pii(text: str) -> str:
    return re.sub(r"\S+@example\.com", "[redacted]", text)


def csv_safe(value: object) -> str:
    return str(value).strip()
