"""Integration tests for the FabricMCPServer (stdio JSON-RPC)."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


def pipe_requests(messages: list[dict]) -> str:
    """Run server, pipe JSON-RPC messages, capture stdout."""
    proc = subprocess.run(
        [sys.executable, "-m", "fabric_mcp.server"],
        cwd=Path(__file__).parent.parent,
        input="".join(json.dumps(m) + "\n" for m in messages),
        capture_output=True,
        text=True,
        timeout=30,
    )
    return proc.stdout


def test_stdio_initialize_and_tools_list() -> None:
    messages = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
    ]
    out = pipe_requests(messages)
    lines = [l for l in out.splitlines() if l.strip()]
    assert len(lines) == 2
    resp1 = json.loads(lines[0])
    resp2 = json.loads(lines[1])
    assert resp1["id"] == 1
    assert resp1["result"]["serverInfo"]["name"] == "fabric-stash-mcp"
    assert resp2["id"] == 2
    tools = resp2["result"]["tools"]
    assert any(t["name"] == "add_fabric" for t in tools)
    assert any(t["name"] == "list_fabrics" for t in tools)
    assert any(t["name"] == "add_project" for t in tools)
    assert any(t["name"] == "estimate_block_yardage" for t in tools)
    assert any(t["name"] == "check_block_availability" for t in tools)
    assert any(t["name"] == "export_json" for t in tools)


def test_stdio_add_fabric_and_list() -> None:
    messages = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
         "params": {"name": "add_fabric",
                    "arguments": {
                        "fabric_id": "F1", "name": "Blue Cotton",
                        "color": "blue", "fiber": "cotton",
                        "width_inches": 44.0, "length_yards": 2.5,
                        "notes": ""
                    }}},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/list", "params": {}},
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call",
         "params": {"name": "list_fabrics", "arguments": {}}},
    ]
    out = pipe_requests(messages)
    lines = [l for l in out.splitlines() if l.strip()]
    assert len(lines) == 4
    add_resp = json.loads(lines[1])
    assert add_resp["id"] == 2
    assert add_resp["result"]["isError"] is False
    list_resp = json.loads(lines[3])
    assert list_resp["id"] == 4
    content = list_resp["result"]["content"]
    assert len(content) > 0
    assert "text" in content[0]


def test_stdio_add_project_and_block() -> None:
    messages = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
         "params": {"name": "add_project",
                    "arguments": {
                        "project_id": "P1", "title": "Baby Quilt",
                        "description": "A test baby quilt", "status": "active"
                    }}},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
         "params": {"name": "add_block_to_project",
                    "arguments": {
                        "project_id": "P1",
                        "block_id": "B1",
                        "name": "Nine Patch",
                        "finished_width_in": 12.0,
                        "finished_length_in": 12.0,
                        "piece_specs": [
                            {"fabric_id": "F1", "piece_count": 4, "piece_width_in": 4.5, "piece_length_in": 4.5},
                        ]
                    }}},
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call",
         "params": {"name": "get_project", "arguments": {"project_id": "P1"}}},
    ]
    out = pipe_requests(messages)
    lines = [l for l in out.splitlines() if l.strip()]
    assert len(lines) == 4
    proj_resp = json.loads(lines[3])
    assert proj_resp["id"] == 4
    assert proj_resp["result"]["isError"] is False


def test_stdio_export_json() -> None:
    messages = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "export_json", "arguments": {}}},
    ]
    out = pipe_requests(messages)
    lines = [l for l in out.splitlines() if l.strip()]
    assert len(lines) == 2
    export_resp = json.loads(lines[1])
    assert export_resp["id"] == 2
    assert export_resp["result"]["isError"] is False
