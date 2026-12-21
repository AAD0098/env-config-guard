"""Load a flat environment schema and prepare masked diagnostics."""

import os
import re
from dataclasses import dataclass, field

_MISSING = object()
_SECRET_NAME = re.compile(r"token|secret|password|passwd|api_?key|private_?key", re.I)
_BOOLEANS = {word: True for word in ("1", "true", "yes", "on")}
_BOOLEANS.update(dict.fromkeys(("0", "false", "no", "off"), False))


@dataclass(frozen=True)
class Field:
    """A required field unless explicitly made optional. Defaults use env syntax."""

    type: type = str
    required: bool = True
    default: object = field(default=_MISSING, repr=False)
    secret: bool = False

    def __post_init__(self):
        if self.type not in (str, int, float, bool, list):
            raise TypeError("unsupported field type")
        if self.default is not _MISSING:
            if self.required:
                raise ValueError("only optional fields can have defaults")
            if not isinstance(self.default, str):
                raise TypeError("defaults must be strings")


def _parse(kind, raw):
    if not isinstance(raw, str):
        raise TypeError
    if kind is bool:
        return _BOOLEANS[raw.strip().lower()]
    if kind is list:
        return [part.strip() for part in raw.split(",") if part.strip()]
    return kind(raw)


def load_config(schema, environ=None):
    """Collect all errors without including input values in diagnostics."""
    source = os.environ if environ is None else environ
    config = {}
    errors = []
    for name, spec in schema.items():
        raw = source.get(name, spec.default)
        if raw is _MISSING:
            if spec.required:
                errors.append(f"{name}: missing required variable")
            continue
        try:
            config[name] = _parse(spec.type, raw)
        except (ValueError, TypeError, KeyError):
            errors.append(f"{name}: expected {spec.type.__name__}")
    if errors:
        raise ValueError("; ".join(errors))
    return config


def redact(config, schema):
    """Mask explicit secrets, common credential names and undeclared keys."""
    masked = dict(config)
    for name in masked:
        if name not in schema or schema[name].secret or _SECRET_NAME.search(name):
            masked[name] = "***"
    return masked
