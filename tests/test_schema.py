"""Tests for the JSON schema definitions."""

from __future__ import annotations

import json

from fabric_mcp.schema import get_schema, PROJECT_SCHEMA


def test_get_schema_has_project_structure() -> None:
    schema = get_schema()
    assert "project" in schema["properties"]
    props = schema["properties"]["project"]["properties"]
    required = ["id", "title", "status", "created_at", "fabrics", "blocks", "scraps"]
    for key in required:
        assert key in props, f"Missing {key} in project properties"


def test_fabric_properties() -> None:
    fabric_schema = PROJECT_SCHEMA["definitions"]["Fabric"]
    assert "id" in fabric_schema["properties"]
    assert "name" in fabric_schema["properties"]
    assert "color" in fabric_schema["properties"]
    assert "fiber" in fabric_schema["properties"]
    assert "width_inches" in fabric_schema["properties"]
    assert "length_yards" in fabric_schema["properties"]
    assert "acquired_date" in fabric_schema["properties"]
    assert "notes" in fabric_schema["properties"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
