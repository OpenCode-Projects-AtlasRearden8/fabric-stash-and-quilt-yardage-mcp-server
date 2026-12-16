STATUS Report: fabric-stash-mcp
===============================

## What was built

A local stdio MCP (Model Context Protocol) server for quilters and sewists whose fabric lives in bins and half-finished plans. Written in Python (standard library only), packaged with setuptools under `src/fabric_mcp/`.

Tools exposed:
- `add_fabric` — add fabric by yardage, width, color, fiber
- `list_fabrics` / `get_fabric` / `delete_fabric` — fabric management
- `add_project` / `get_project` — project tracking
- `add_block_to_project` — quilt block with piece specs referencing fabrics
- `add_fabric_to_project` — associate a fabric with a project
- `add_scrap_to_project` — record scraps for reuse
- `estimate_block_yardage` — yardage estimate for a block given piece specs and finished width
- `check_block_availability` — check if a block can be made from fabrics + scraps
- `export_json` — export all fabrics, projects, blocks, scraps as one JSON document

Data storage: plain local JSON files under `~/.fabric-stash-mcp/` (configurable). No network access, no API keys, no external services, no accounts.

## How to run it

Install once:
```
cd fabric-stash-and-quilt-yardage-mcp-server
pip install -e . --break-system-packages
```
Or run directly from source:
```
python -m fabric_mcp.server
```

The server speaks JSON-RPC 2.0 over stdin/stdout. Example (copy-paste):
```
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' | python -m fabric_mcp.server
```
Then call tools via `tools/call` (see README.md Usage section for all copy-paste commands).

## Verification results

- `pip install -e . --break-system-packages` succeeds; console script and module entry point both resolve.
- `python3 -m pytest tests/` -> 21 tests pass (0 failures).
  - test_store.py (8): fabric add/get/list/delete/clear/scrap-no-corruption, custom data dir, export_json
  - test_yardage.py (7): yardage estimation basic/single/multiple blocks, availability can-make/shortage/empty
  - test_schema.py (2): schema structure and fabric properties
  - test_server.py (4): stdio initialize, tools/list, add_fabric+list_fabrics, project+block+get, export_json
- End-to-end smoke test (piping 9 JSON-RPC messages into one server process): initialize -> add_fabric -> add_project -> add_fabric_to_project -> add_block_to_project -> add_scrap_to_project -> estimate_block_yardage -> check_block_availability -> export_json all succeed. Availability correctly reports `can_make: true` with available yards including scrap (2.5 + 0.5 = 3.0).

## Known gaps

- No standalone CLI subcommands (all interaction is via piped JSON-RPC); the README Usage section uses copy-paste JSON-RPC one-liners.
- Tool responses are JSON strings embedded in `content[0].text` rather than native JSON objects (follows MCP text-content convention; consumers parse the inner JSON).
- Data directory default is `~/.fabric-stash-mcp/`; custom directories must be set in code via `FabricStore(data_dir=...)`.
- Project file editing (e.g. changing status) is done by direct file edit; no dedicated server tool for project modification/deletion.
- The yardage estimator is a conservative straight-grain estimate with no seam allowance or waste factor.
- `check_block_availability` looks only inside the specified project's fabrics/scraps, not the global store.

## Files

idea.md | README.md | LICENSE | STATUS.md | GUIDE_QUICKSTART.md | GUIDE_USER.md | GUIDE_REFERENCE.md | pyproject.toml | src/fabric_mcp/*.py | tests/*.py
