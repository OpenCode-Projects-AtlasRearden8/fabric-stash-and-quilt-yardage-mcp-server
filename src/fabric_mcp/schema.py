"""JSON Schema definitions for fabric stash and quilt yardage."""

from __future__ import annotations

from typing import Any, Dict


PROJECT_SCHEMA: Dict[str, Any] = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "FabricStashQuiltProject",
    "type": "object",
    "required": ["project"],
    "additionalProperties": False,
    "properties": {
        "project": {
            "type": "object",
            "required": ["id", "title", "status", "created_at", "fabrics", "blocks", "scraps"],
            "additionalProperties": False,
            "properties": {
                "id": {"type": "string"},
                "title": {"type": "string"},
                "description": {"type": "string"},
                "status": {"type": "string", "enum": ["active", "completed", "archived"]},
                "created_at": {"type": "string", "format": "date-time"},
                "notes": {"type": "string"},
                "fabrics": {
                    "type": "array",
                    "items": {"$ref": "#/definitions/Fabric"}
                },
                "blocks": {
                    "type": "array",
                    "items": {"$ref": "#/definitions/QuiltBlock"}
                },
                "scraps": {
                    "type": "array",
                    "items": {"$ref": "#/definitions/ScrapEntry"}
                }
            }
        }
    },
    "definitions": {
        "Fabric": {
            "type": "object",
            "required": ["id", "name", "color", "fiber", "width_inches", "length_yards", "acquired_date", "notes"],
            "additionalProperties": False,
            "properties": {
                "id": {"type": "string"},
                "name": {"type": "string"},
                "color": {"type": "string", "enum": ["black", "white", "red", "blue", "green", "yellow", "orange", "purple", "pink", "multi"]},
                "fiber": {"type": "string", "enum": ["cotton", "wool", "silk", "synthetic", "linen", "bamboo"]},
                "width_inches": {"type": "number", "minimum": 1},
                "length_yards": {"type": "number", "minimum": 0},
                "acquired_date": {"type": "string", "format": "date-time"},
                "notes": {"type": "string"}
            }
        },
        "QuiltBlock": {
            "type": "object",
            "required": ["id", "name", "finished_width_in", "finished_length_in", "piece_specs"],
            "additionalProperties": False,
            "properties": {
                "id": {"type": "string"},
                "name": {"type": "string"},
                "finished_width_in": {"type": "number", "minimum": 0.1},
                "finished_length_in": {"type": "number", "minimum": 0.1},
                "piece_specs": {
                    "type": "array",
                    "items": {"$ref": "#/definitions/PieceSpec"}
                }
            }
        },
        "PieceSpec": {
            "type": "object",
            "required": ["fabric_id", "piece_count", "piece_width_in", "piece_length_in"],
            "additionalProperties": False,
            "properties": {
                "fabric_id": {"type": "string"},
                "piece_count": {"type": "integer", "minimum": 1},
                "piece_width_in": {"type": "number", "minimum": 0.1},
                "piece_length_in": {"type": "number", "minimum": 0.1}
            }
        },
        "ScrapEntry": {
            "type": "object",
            "required": ["id", "fabric_id", "amount_yards"],
            "additionalProperties": False,
            "properties": {
                "id": {"type": "string"},
                "fabric_id": {"type": "string"},
                "amount_yards": {"type": "number", "minimum": 0},
                "notes": {"type": "string"}
            }
        }
    }
}


def get_schema() -> Dict[str, Any]:
    """Return the project JSON schema."""
    return PROJECT_SCHEMA


def validate_instance(instance: Dict[str, Any]) -> tuple[bool, str]:
    """Basic validation - in production would use jsonschema library.
    Returns (is_valid, error_message)."""
    if not isinstance(instance, dict):
        return False, "Root must be an object"
    if "project" not in instance:
        return False, "Missing 'project' key"
    project = instance["project"]
    required_keys = ["id", "title", "status", "created_at", "fabrics", "blocks", "scraps"]
    for key in required_keys:
        if key not in project:
            return False, f"Missing required project field: {key}"
    return True, ""
