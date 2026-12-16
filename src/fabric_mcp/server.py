"""Local stdio MCP server for quilters and sewists."""

from __future__ import annotations

import json
import sys
from typing import Any

from .models import Fabric, FabricColor, FiberType, QuiltBlock, QuiltProject
from .store import FabricStore
from . import yardage as yardage_mod

# ---------------------------------------------------------------------------
# Tool definitions
# ---------------------------------------------------------------------------

TOOL_DEFINITIONS: list[dict[str, Any]] = [
    {
        "name": "add_fabric",
        "description": "Add a fabric entry to the local store by yardage, width, color, and fiber.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "fabric_id": {"type": "string", "description": "Unique fabric id"},
                "name": {"type": "string", "description": "Fabric name"},
                "color": {"type": "string", "enum": ["black", "white", "red", "blue", "green", "yellow", "orange", "purple", "pink", "multi"]},
                "fiber": {"type": "string", "enum": ["cotton", "wool", "silk", "synthetic", "linen", "bamboo"]},
                "width_inches": {"type": "number", "description": "Fabric width in inches (e.g., 44 for standard cotton, 108 for wideback)"},
                "length_yards": {"type": "number", "description": "Available yardage"},
                "notes": {"type": "string", "description": "Optional notes"}
            },
            "required": ["fabric_id", "name", "color", "fiber", "width_inches", "length_yards"]
        }
    },
    {
        "name": "list_fabrics",
        "description": "List all fabrics in the store.",
        "inputSchema": {"type": "object", "properties": {}}
    },
    {
        "name": "get_fabric",
        "description": "Get a single fabric by id.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "fabric_id": {"type": "string"}
            },
            "required": ["fabric_id"]
        }
    },
    {
        "name": "delete_fabric",
        "description": "Delete a fabric by id.",
        "inputSchema": {
            "type": "object",
            "properties": {"fabric_id": {"type": "string"}},
            "required": ["fabric_id"]
        }
    },
    {
        "name": "add_project",
        "description": "Create a new quilt project.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "title": {"type": "string"},
                "description": {"type": "string"},
                "status": {"type": "string", "enum": ["active", "completed", "archived"]},
                "notes": {"type": "string"}
            },
            "required": ["project_id", "title"]
        }
    },
    {
        "name": "get_project",
        "description": "Get a project by id.",
        "inputSchema": {
            "type": "object",
            "properties": {"project_id": {"type": "string"}},
            "required": ["project_id"]
        }
    },
    {
        "name": "add_block_to_project",
        "description": "Add a quilt block (with piece specs referencing fabric ids) to a project.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "block_id": {"type": "string"},
                "name": {"type": "string"},
                "finished_width_in": {"type": "number"},
                "finished_length_in": {"type": "number"},
                "piece_specs": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "fabric_id": {"type": "string"},
                            "piece_count": {"type": "integer"},
                            "piece_width_in": {"type": "number"},
                            "piece_length_in": {"type": "number"}
                        },
                        "required": ["fabric_id", "piece_count", "piece_width_in", "piece_length_in"]
                    }
                }
            },
            "required": ["project_id", "block_id", "name", "finished_width_in", "finished_length_in", "piece_specs"]
        }
    },
    {
        "name": "add_fabric_to_project",
        "description": "Add a fabric to a project (also stores it in the fabric store).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "fabric_id": {"type": "string"},
                "name": {"type": "string"},
                "color": {"type": "string", "enum": ["black", "white", "red", "blue", "green", "yellow", "orange", "purple", "pink", "multi"]},
                "fiber": {"type": "string", "enum": ["cotton", "wool", "silk", "synthetic", "linen", "bamboo"]},
                "width_inches": {"type": "number"},
                "length_yards": {"type": "number"},
                "notes": {"type": "string"}
            },
            "required": ["project_id", "fabric_id", "name", "color", "fiber", "width_inches", "length_yards"]
        }
    },
    {
        "name": "add_scrap_to_project",
        "description": "Record a scrap (leftover piece) against a fabric in a project.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "scrap_id": {"type": "string"},
                "fabric_id": {"type": "string"},
                "amount_yards": {"type": "number"},
                "notes": {"type": "string"}
            },
            "required": ["project_id", "scrap_id", "fabric_id", "amount_yards"]
        }
    },
    {
        "name": "estimate_block_yardage",
        "description": "Estimate yardage needed for a block, given block piece specs and finished width.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "piece_specs": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "fabric_id": {"type": "string"},
                            "piece_count": {"type": "integer"},
                            "piece_width_in": {"type": "number"},
                            "piece_length_in": {"type": "number"}
                        },
                        "required": ["fabric_id", "piece_count", "piece_width_in", "piece_length_in"]
                    }
                },
                "finished_width_in": {"type": "number"}
            },
            "required": ["piece_specs", "finished_width_in"]
        }
    },
    {
        "name": "check_block_availability",
        "description": "Check whether a named block in a project can be made given available fabrics and scraps.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "block_name": {"type": "string"}
            },
            "required": ["project_id", "block_name"]
        }
    },
    {
        "name": "export_json",
        "description": "Export all stored fabrics, projects, and scraps as a single JSON document.",
        "inputSchema": {"type": "object", "properties": {}}
    },
]

# tool name -> handler function name
HANDLERS = {
    "add_fabric": "handle_add_fabric",
    "list_fabrics": "handle_list_fabrics",
    "get_fabric": "handle_get_fabric",
    "delete_fabric": "handle_delete_fabric",
    "add_project": "handle_add_project",
    "get_project": "handle_get_project",
    "add_block_to_project": "handle_add_block_to_project",
    "add_fabric_to_project": "handle_add_fabric_to_project",
    "add_scrap_to_project": "handle_add_scrap_to_project",
    "estimate_block_yardage": "handle_estimate_block_yardage",
    "check_block_availability": "handle_check_block_availability",
    "export_json": "handle_export_json",
}


# ---------------------------------------------------------------------------
# Server
# ---------------------------------------------------------------------------


class FabricMCPServer:
    """A minimal stdio JSON-RPC MCP server."""

    PROTOCOL_VERSION = "2024-11-05"

    def __init__(self, store: FabricStore | None = None) -> None:
        self.store = store if store is not None else FabricStore()
        self._initialized = False

    # -- MCP protocol ---------------------------------------------------

    def handle_message(self, message: dict[str, Any]) -> dict[str, Any] | None:
        """Handle a single JSON-RPC message. Returns a response dict or None."""
        if not isinstance(message, dict):
            return None
        # Notification: no id -> server does not reply
        if message.get("id") is None:
            return None
        method = message.get("method")
        if method is None:
            return None
        msg_id = message["id"]
        result = self._dispatch(method, message.get("params", {}) or {})
        return {"jsonrpc": "2.0", "id": msg_id, "result": result}

    def _dispatch(self, method: str, params: dict[str, Any]) -> dict[str, Any]:
        if method == "initialize":
            return {
                "protocolVersion": self.PROTOCOL_VERSION,
                "capabilities": {
                    "tools": {"listChanged": False}
                },
                "serverInfo": {"name": "fabric-stash-mcp", "version": "1.0.0"},
            }
        if method == "tools/list":
            return {"tools": TOOL_DEFINITIONS}
        if method == "tools/call":
            name = params.get("name")
            arguments = params.get("arguments", {}) or {}
            handler_name = HANDLERS.get(name)
            if handler_name is None:
                raise ValueError(f"Unknown tool: {name}")
            handler = getattr(self, handler_name)
            try:
                result = handler(**arguments)
            except Exception as exc:
                return {
                    "content": [{"type": "text", "text": f"Error: {exc}"}],
                    "isError": True,
                }
            return {
                "content": [{"type": "text", "text": json.dumps(result, indent=2, sort_keys=True)}],
                "isError": False,
            }
        raise ValueError(f"Unsupported method: {method}")

    # -- Tool handlers ---------------------------------------------------

    def handle_add_fabric(self, fabric_id: str, name: str, color: str,
                          fiber: str, width_inches: float, length_yards: float,
                          notes: str = "") -> dict[str, Any]:
        self.store.add_fabric(fabric_id, name, color, fiber, width_inches, length_yards, notes=notes)
        return {"added": {"id": fabric_id, "name": name, "color": color, "fiber": fiber,
                          "width_inches": width_inches, "length_yards": length_yards}}

    def handle_list_fabrics(self) -> list[dict[str, Any]]:
        return self.store.list_fabrics()

    def handle_get_fabric(self, fabric_id: str) -> dict[str, Any] | None:
        return self.store.get_fabric(fabric_id)

    def handle_delete_fabric(self, fabric_id: str) -> dict[str, Any]:
        self.store.delete_fabric(fabric_id)
        return {"deleted": fabric_id}

    def handle_add_project(self, project_id: str, title: str, description: str = "",
                           status: str = "active", notes: str = "") -> dict[str, Any]:
        self.store.add_project(project_id, title, description=description, status=status, notes=notes)
        return {"added": {"id": project_id, "title": title, "status": status}}

    def handle_get_project(self, project_id: str) -> dict[str, Any] | None:
        return self.store.get_project(project_id)

    def handle_add_block_to_project(self, project_id: str, block_id: str, name: str,
                                     finished_width_in: float, finished_length_in: float,
                                     piece_specs: list[dict[str, Any]]) -> dict[str, Any]:
        self.store.add_block_to_project(project_id, block_id, name,
                                          finished_width_in, finished_length_in,
                                          piece_specs)
        return {"added_block": {"id": block_id, "name": name,
                                 "finished_width_in": finished_width_in,
                                 "finished_length_in": finished_length_in}}

    def handle_add_fabric_to_project(self, project_id: str, fabric_id: str, name: str,
                                     color: str, fiber: str, width_inches: float,
                                     length_yards: float, notes: str = "") -> dict[str, Any]:
        self.store.add_fabric(fabric_id, name, color, fiber, width_inches, length_yards, notes=notes)
        self.store.associate_fabric_with_project(project_id, fabric_id, name,
                                                  color, fiber, width_inches,
                                                  length_yards, notes=notes)
        return {"added": {"fabric_id": fabric_id, "project_id": project_id}}

    def handle_add_scrap_to_project(self, project_id: str, scrap_id: str,
                                    fabric_id: str, amount_yards: float,
                                    notes: str = "") -> dict[str, Any]:
        self.store.add_scrap(project_id, scrap_id, fabric_id, amount_yards, notes=notes)
        return {"added_scrap": {"id": scrap_id, "fabric_id": fabric_id, "amount_yards": amount_yards}}

    def handle_estimate_block_yardage(self, piece_specs: list[dict[str, Any]],
                                       finished_width_in: float) -> dict[str, Any]:
        needs = yardage_mod.estimate_block_yardage(piece_specs, finished_width_in)
        return {"yardage_needed": needs, "total": sum(needs.values())}

    def handle_check_block_availability(self, project_id: str, block_name: str) -> dict[str, Any]:
        project = self.store.get_project(project_id)
        if project is None:
            raise ValueError(f"Project {project_id} not found")
        for block in project["blocks"]:
            if block["name"] == block_name:
                check = yardage_mod.check_block_availability(project, block)
                check["block"] = block_name
                check["project_id"] = project_id
                return check
        raise ValueError(f"Block {block_name} not found in project {project_id}")

    def handle_export_json(self) -> dict[str, Any]:
        return self.store.export_json()

    # -- stdio loop ------------------------------------------------------

    def run(self) -> None:
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                message = json.loads(line)
            except json.JSONDecodeError:
                continue
            response = self.handle_message(message)
            if response is not None:
                sys.stdout.write(json.dumps(response) + "\n")
                sys.stdout.flush()


def main() -> None:
    server = FabricMCPServer()
    server.run()


if __name__ == "__main__":
    main()
