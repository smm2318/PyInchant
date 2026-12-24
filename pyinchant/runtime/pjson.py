"""PJSON v1 parser, serializer, and lightweight schema validator.

PJSON documents are JSON text with a small, explicit envelope:
    {"$meta": {}, "$schema": {}, "$data": ...}

The schema implementation intentionally supports a documented subset rather
than claiming full JSON Schema compatibility.
"""

from __future__ import annotations

import json
from typing import Any


class PJSONValidationError(ValueError):
    """Raised when a PJSON document fails envelope or schema validation."""

    def __init__(self, errors: list[str]) -> None:
        self.errors = tuple(errors)
        super().__init__("PJSON validation failed: " + "; ".join(errors))


def _is_type(value: Any, expected: str) -> bool:
    checks = {
        "object": lambda item: isinstance(item, dict),
        "array": lambda item: isinstance(item, list),
        "string": lambda item: isinstance(item, str),
        "integer": lambda item: isinstance(item, int) and not isinstance(item, bool),
        "number": lambda item: isinstance(item, (int, float)) and not isinstance(item, bool),
        "boolean": lambda item: isinstance(item, bool),
        "null": lambda item: item is None,
    }
    check = checks.get(expected)
    return check(value) if check is not None else False


def _validate_value(value: Any, schema: dict[str, Any], path: str, errors: list[str]) -> None:
    expected = schema.get("type")
    allowed_types = {"object", "array", "string", "integer", "number", "boolean", "null"}

    if expected is not None:
        if expected not in allowed_types:
            errors.append(f"{path}: unsupported schema type {expected!r}")
            return
        if not _is_type(value, expected):
            errors.append(f"{path}: expected {expected}")
            return

    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: value is not one of the allowed enum values")

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        for keyword, comparator in (
            ("minimum", lambda actual, bound: actual >= bound),
            ("maximum", lambda actual, bound: actual <= bound),
        ):
            bound = schema.get(keyword)
            if bound is not None and not comparator(value, bound):
                errors.append(f"{path}: value must be {keyword} {bound}")

    if isinstance(value, str):
        min_length = schema.get("minLength")
        max_length = schema.get("maxLength")
        if min_length is not None and len(value) < min_length:
            errors.append(f"{path}: string is shorter than minLength {min_length}")
        if max_length is not None and len(value) > max_length:
            errors.append(f"{path}: string is longer than maxLength {max_length}")

    if isinstance(value, dict):
        required = schema.get("required", [])
        properties = schema.get("properties", {})
        if not isinstance(required, list) or not all(isinstance(item, str) for item in required):
            errors.append(f"{path}: schema 'required' must be an array of strings")
            required = []
        if not isinstance(properties, dict):
            errors.append(f"{path}: schema 'properties' must be an object")
            properties = {}

        for key in required:
            if key not in value:
                errors.append(f"{path}: missing required property {key!r}")

        for key, child_value in value.items():
            child_schema = properties.get(key)
            if child_schema is None:
                if schema.get("additionalProperties", True) is False:
                    errors.append(f"{path}.{key}: additional property is not allowed")
                continue
            if not isinstance(child_schema, dict):
                errors.append(f"{path}.{key}: property schema must be an object")
                continue
            _validate_value(child_value, child_schema, f"{path}.{key}", errors)

    if isinstance(value, list):
        item_schema = schema.get("items")
        if item_schema is not None:
            if not isinstance(item_schema, dict):
                errors.append(f"{path}: schema 'items' must be an object")
            else:
                for index, item in enumerate(value):
                    _validate_value(item, item_schema, f"{path}[{index}]", errors)


def validate(document: Any) -> list[str]:
    """Return validation errors for a PJSON v1 document; an empty list means valid."""
    errors: list[str] = []
    if not isinstance(document, dict):
        return ["$: PJSON document must be an object"]

    allowed_keys = {"$meta", "$schema", "$data"}
    unknown_keys = set(document) - allowed_keys
    if unknown_keys:
        errors.append(f"$: unsupported top-level keys: {', '.join(sorted(unknown_keys))}")
    if "$data" not in document:
        errors.append("$: missing required '$data' section")

    metadata = document.get("$meta", {})
    schema = document.get("$schema", {})
    if not isinstance(metadata, dict):
        errors.append("$meta: metadata must be an object")
    if not isinstance(schema, dict):
        errors.append("$schema: schema must be an object")

    if errors:
        return errors

    if schema:
        _validate_value(document["$data"], schema, "$data", errors)
    return errors


def loads(text: str, *, validate_schema: bool = True) -> dict[str, Any]:
    """Parse PJSON text and optionally validate its envelope and schema."""
    document = json.loads(text)
    if not isinstance(document, dict):
        raise PJSONValidationError(["$: PJSON document must be an object"])
    errors = validate(document)
    if errors and validate_schema:
        raise PJSONValidationError(errors)
    if errors:
        # Even with schema validation disabled, the document envelope must be valid.
        envelope_errors = [
            error for error in errors
            if error.startswith("$:") or error.startswith("$meta:") or error.startswith("$schema:")
        ]
        if envelope_errors:
            raise PJSONValidationError(envelope_errors)
    return document


def dumps(
    data: Any,
    *,
    metadata: dict[str, Any] | None = None,
    schema: dict[str, Any] | None = None,
    indent: int | None = 2,
    validate_schema: bool = True,
) -> str:
    """Serialize data into a PJSON v1 document."""
    document = {
        "$meta": {} if metadata is None else metadata,
        "$schema": {} if schema is None else schema,
        "$data": data,
    }
    errors = validate(document)
    if errors and validate_schema:
        raise PJSONValidationError(errors)
    if errors:
        envelope_errors = [
            error for error in errors
            if error.startswith("$:") or error.startswith("$meta:") or error.startswith("$schema:")
        ]
        if envelope_errors:
            raise PJSONValidationError(envelope_errors)
    return json.dumps(document, ensure_ascii=False, indent=indent)


def from_json(
    text: str,
    *,
    metadata: dict[str, Any] | None = None,
    schema: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Wrap ordinary JSON data in a PJSON v1 document."""
    return {
        "$meta": {} if metadata is None else metadata,
        "$schema": {} if schema is None else schema,
        "$data": json.loads(text),
    }


def to_json(document: dict[str, Any], *, indent: int | None = 2) -> str:
    """Export only the PJSON '$data' payload as ordinary JSON."""
    errors = validate(document)
    if errors:
        raise PJSONValidationError(errors)
    return json.dumps(document["$data"], ensure_ascii=False, indent=indent)


__all__ = [
    "PJSONValidationError",
    "dumps",
    "from_json",
    "loads",
    "to_json",
    "validate",
]
