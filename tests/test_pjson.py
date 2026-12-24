import json

import pytest

from pyinchant.runtime import pjson


def test_pjson_round_trip_with_metadata_and_schema() -> None:
    schema = {
        "type": "object",
        "required": ["name", "age"],
        "properties": {
            "name": {"type": "string", "minLength": 1},
            "age": {"type": "integer", "minimum": 0},
        },
        "additionalProperties": False,
    }
    encoded = pjson.dumps(
        {"name": "Jojo", "age": 13},
        metadata={"title": "Profile", "version": 1},
        schema=schema,
    )
    document = pjson.loads(encoded)

    assert document["$meta"]["title"] == "Profile"
    assert document["$data"] == {"name": "Jojo", "age": 13}
    assert pjson.validate(document) == []


def test_pjson_rejects_schema_mismatch() -> None:
    schema = {
        "type": "object",
        "required": ["name"],
        "properties": {"age": {"type": "integer", "minimum": 0}},
    }
    with pytest.raises(pjson.PJSONValidationError):
        pjson.dumps({"age": -2}, schema=schema)


def test_pjson_to_json_exports_data_only() -> None:
    document = pjson.loads(
        '{"$meta":{"title":"Example"},"$schema":{},"$data":{"enabled":true}}'
    )
    exported = pjson.to_json(document)
    assert json.loads(exported) == {"enabled": True}


def test_pjson_from_json_wraps_standard_json() -> None:
    document = pjson.from_json('{"items":[1,2,3]}', metadata={"source": "json"})
    assert document["$data"] == {"items": [1, 2, 3]}
    assert pjson.validate(document) == []


def test_pjson_requires_data_section() -> None:
    with pytest.raises(pjson.PJSONValidationError):
        pjson.loads('{"$meta":{}}')


def test_pjson_rejects_malformed_schema_without_crashing() -> None:
    document = {
        "$meta": {},
        "$schema": {"type": ["object", "array"]},
        "$data": {},
    }
    errors = pjson.validate(document)
    assert any("unsupported schema type" in error for error in errors)


def test_pjson_namespace_is_available_without_import(tmp_path, capsys) -> None:
    from pyinchant.cli import main

    source = tmp_path / "pjson_builtin.pyi"
    source.write_text(
        'document = pjson.loads(\'{"$meta":{},"$schema":{},"$data":{"value":42}}\')\n'
        'print(document["$data"]["value"])\n'
        'print(json.dumps({"ok": True}, sort_keys=True))\n',
        encoding="utf-8",
    )
    assert main(["run", str(source)]) == 0
    assert capsys.readouterr().out.splitlines() == ["42", '{"ok": true}']
