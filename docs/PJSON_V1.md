# PJSON v1

PJSON (PyInchant JSON) is a JSON-based document format. Every PJSON v1 file is
valid JSON text and uses a fixed top-level envelope:

```json
{
  "$meta": {
    "title": "Example",
    "version": 1
  },
  "$schema": {
    "type": "object",
    "required": ["name"],
    "properties": {
      "name": { "type": "string", "minLength": 1 },
      "age": { "type": "integer", "minimum": 0 }
    },
    "additionalProperties": false
  },
  "$data": {
    "name": "Example",
    "age": 12
  }
}
```

## Sections

- `$meta` is optional metadata and must be an object. Its contents are application-defined.
- `$schema` is optional validation rules and must be an object.
- `$data` is required and contains the actual application data. It may be any JSON value.

Only these three top-level keys are reserved in PJSON v1. Keeping user content inside
`$data` avoids collisions between application keys and PJSON control sections.

## Supported schema subset

The first implementation supports:

- Types: `object`, `array`, `string`, `integer`, `number`, `boolean`, `null`.
- `required`, `properties`, and `additionalProperties: false` for objects.
- `items` for array elements.
- `enum` for allowed values.
- `minimum` and `maximum` for numbers.
- `minLength` and `maxLength` for strings.

This is a deliberately small PyInchant schema subset, **not full JSON Schema support**.
Unknown schema keywords are currently ignored. Unsupported declared types are reported
as validation errors.

## Runtime API

The PyInchant runtime exposes `pjson` and standard-library `json` to executed `.pyi`
programs automatically. No import is needed in those programs.

- `pjson.loads(text, validate_schema=True)`: parse and validate a PJSON document.
- `pjson.dumps(data, metadata=None, schema=None, indent=2)`: create a PJSON document.
- `pjson.validate(document)`: return a list of validation errors; an empty list means valid.
- `pjson.from_json(text, metadata=None, schema=None)`: wrap ordinary JSON data.
- `pjson.to_json(document, indent=2)`: export only the `$data` payload as standard JSON.
- `pjson.PJSONValidationError`: exception raised for invalid PJSON documents.

Ordinary `.json` files continue to use the standard `json` module, also supplied by
the runtime. PJSON text itself is JSON-compatible; the `.pjson` extension identifies
the envelope convention and validation behavior.

## Interoperability

Exporting with `pjson.to_json` intentionally emits the data payload and omits PJSON
metadata and schema. Use ordinary JSON serialization of the complete document when
you need to preserve the envelope as JSON text.

## Version boundary

This document defines the initial PJSON v1 contract. The validator is intentionally
limited to the listed keywords. Future additions must preserve the v1 envelope and
must not silently reinterpret existing JSON values.
