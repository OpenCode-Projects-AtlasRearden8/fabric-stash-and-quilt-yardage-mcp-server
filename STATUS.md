STATUS Report: fabric-stash-mcp
===============================

## What was built

A local stdio MCP (Model Context Protocol) server written in pure Python (standard library only). It runs as `python -m fabric_mcp.server` or via the console script `fabric-stash-mcp`. It implements 11 JSON-RPC tools:

- **Fabric management**: `add_fabric`, `list_fabrics`, `get_fabric`, `delete_fabric`
- **Project tracking**: `add_project`, `get_project`
- **Blocks & piece specs**: `add_block_to_project`, `add_fabric_to_project`
- **Scraps**: `add_scrap_to_project`
- **Yardage estimation**: `estimate_block_yardage`
- **Availability check**: `check_block_availability`
- **Export**: `export_json`

Data lives on disk as plain JSON files under `~/.fabric-stash-mcp/` (configurable data dir). No network calls, no API keys, no external services, no accounts. Every write atomically flushes to disk (temp file then rename), so partial writes never corrupt anything.

Key modules (`src/fabric_mcp/`):
- `models.py` — Fabric, FiberType, ColorEnum, QuiltBlock, QuiltProject, ScrapEntry dataclasses + schemas.
- `store.py` — `FabricStore` with add/get/list/delete/clear/associate/scrap operations.
- `yardage.py` — yardage estimation per block and availability checks.
- `server.py` — stdio JSON-RPC MCP server implementing all 11 tools.
- `schema.py` — JSON Schema definitions (draft-07).
- `__init__.py` — package init.

Tests: 21 pytest tests pass offline (`npm test` equivalent = `pytest`). Covers store, yardage, schema, server integration, and end-to-end piped messages.

## How to run it

1. Install once:
   ```
   cd fabric-stash-and-quilt-yardage-mcp-server
   pip install -e . --break-system-packages
   ```
2. Start the server:
   ```
   python -m fabric_mcp.server
   ```
   Or directly without installing:
   ```
   python -m fabric_mcp.server
   ```

The server speaks JSON-RPC 2.0 over stdin/stdout. Copy-paste commands send one line of JSON on stdin and print one line of JSON on stdout. Each pipe starts a fresh process, so data persists across invocations even though nothing stays running.

**Quick smoke test** (one server process, nine piped messages):

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' | python -m fabric_mcp.server
printf '%s\n' '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}' | python -m fabric_mcp.server
printf '%s\n' '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"add_fabric","arguments":{"fabric_id":"F1","name":"Blue Cotton","color":"blue","fiber":"cotton","width_inches":44.0,"length_yards":2.5,"notes":""}}}' | python -m fabric_mcp.server
...
```

See README.md for every command (IDs 1–10 above).

## Verification results

- **Build**: `pip install -e . --break-system-packages` succeeds; editable wheel created; module entry point resolves.
- **Tests**: `cd /workspace/opencode-lab/fabric-stash-and-quilt-yardage-mcp-server && python3 -m pytest tests/ -q` → **21 passed, 0 failed**.
  - `tests/test_schema.py` (2): schema structure, fabric properties.
  - `tests/test_store.py` (8): add/get/list/delete/default/custom/data-dir/export/clear/scrap-no-corruption.
  - `tests/test_yardage.py` (7): basic/single/multiple blocks, can-make/shortage/empty-block.
  - `tests/test_server.py` (4): initialize, tools/list, add_fabric+list_fabrics, add_project+block+get, export_json.
- **End-to-end smoke test** (9 piped JSON-RPC messages into one server process): initialize → add_fabric → add_project → add_fabric_to_project → add_block_to_project → add_scrap_to_project → estimate_block_yardage → check_block_availability → export_json. All succeed. Availability correctly reports `can_make: true`, available yards including scrap (2.5 F1 + 0.5 SCRAP1 = 3.0 vs needed 0.375), shortages empty.
- **Server start** via both `python -m fabric_mcp.server` and installed console script works; stderr empty.

## Known gaps

1. **No standalone CLI subcommands.** Interaction is entirely via piped JSON-RPC. The copy-paste commands in README are the recommended way; they can be copied verbatim.
2. **Tool responses embed text payloads**, not native JSON objects. Consumers parse `result.content[0].text` and look inside for the inner JSON. This follows the standard MCP "text content" convention.
3. **`check_block_availability` looks only at fabrics and scraps inside the specified project**. It does NOT scan the global fabric store. If you need cross-project shortage info, call `estimate_block_yardage` per block and sum per fabric yourself, or extend the tool.
4. **Quarterly yardage estimator assumes straight grain with no seam allowance or waste factor**. Real cutting needs extra margin; use estimates as planning guides, not final cut counts.
5. **Wideback (108") vs standard (44")** changes length dramatically. Always record the real bolt width when adding fabric; mis-recorded widths skew yardage estimates by ~2.5×.
6. **Project file editing** (changing status, deleting projects) must be done manually since there is no dedicated server tool for project modification/deletion. Data directory defaults to `~/.fabric-stash-mcp/`.
7. **Scraps embedded in project files** mean the `scraps/` directory stays empty. Adding separate scrap files would require restructuring; keep them in project arrays for now.
8. **Python 3.13** required; earlier versions (3.10+) work too. The build uses setuptools editable mode.
9. **No unit tests for the YAML/JSON schema validation beyond basic existence checks**; production clients should validate incoming requests against the schemas before calling handlers.
10. **No documentation of how to migrate existing data** if moving from an old spreadsheet or other system.

## Files

- `idea.md` — problem statement (concrete, real example)
- `README.md` — usage section with copy-paste commands, tools table, data layout, license credit
- `LICENSE` — MIT License, copyright line exactly `Copyright (c) 2026 Asdale Dynamics, LLC`
- `STATUS.md` — this report
- `pyproject.toml` — package config, entry points, pytest settings
- `src/fabric_mcp/__init__.py`, `models.py`, `schema.py`, `server.py`, `store.py`, `yardage.py`
- `tests/`: test_schema.py, test_server.py, test_store.py, test_yardage.py
