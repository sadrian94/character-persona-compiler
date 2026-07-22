"""Small dependency-free validator for this repository's JSON Schema subset."""

from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any


class SchemaValidationError(ValueError):
    """Raised when a document fails its declared schema contract."""


def _matches_type(value: Any, expected: str) -> bool:
    if expected == "object":
        return isinstance(value, Mapping)
    if expected == "array":
        return isinstance(value, list)
    if expected == "string":
        return isinstance(value, str)
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    raise SchemaValidationError(f"Unsupported schema type: {expected}")


def validate(instance: Any, schema: Mapping[str, Any], path: str = "$") -> None:
    if "const" in schema and instance != schema["const"]:
        raise SchemaValidationError(f"{path}: expected constant {schema['const']!r}")
    if "enum" in schema and instance not in schema["enum"]:
        raise SchemaValidationError(f"{path}: expected one of {schema['enum']!r}")

    expected_type = schema.get("type")
    if expected_type and not _matches_type(instance, expected_type):
        raise SchemaValidationError(f"{path}: expected {expected_type}")

    if isinstance(instance, str):
        if len(instance) < schema.get("minLength", 0):
            raise SchemaValidationError(f"{path}: string is shorter than minLength")
        if "pattern" in schema and not re.search(schema["pattern"], instance):
            raise SchemaValidationError(f"{path}: does not match required pattern")

    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if instance < schema.get("minimum", float("-inf")):
            raise SchemaValidationError(f"{path}: below minimum")
        if instance > schema.get("maximum", float("inf")):
            raise SchemaValidationError(f"{path}: above maximum")

    if isinstance(instance, list):
        if len(instance) < schema.get("minItems", 0):
            raise SchemaValidationError(f"{path}: fewer items than minItems")
        if schema.get("uniqueItems") and len({repr(item) for item in instance}) != len(instance):
            raise SchemaValidationError(f"{path}: items must be unique")
        if "items" in schema:
            for index, item in enumerate(instance):
                validate(item, schema["items"], f"{path}[{index}]")

    if isinstance(instance, Mapping):
        if len(instance) < schema.get("minProperties", 0):
            raise SchemaValidationError(f"{path}: fewer properties than minProperties")
        properties = schema.get("properties", {})
        for required in schema.get("required", []):
            if required not in instance:
                raise SchemaValidationError(f"{path}: missing required property {required!r}")
        additional = schema.get("additionalProperties", True)
        for key, value in instance.items():
            key_path = f"{path}.{key}"
            if key in properties:
                validate(value, properties[key], key_path)
            elif additional is False:
                raise SchemaValidationError(f"{key_path}: additional property is not allowed")
            elif isinstance(additional, Mapping):
                validate(value, additional, key_path)
