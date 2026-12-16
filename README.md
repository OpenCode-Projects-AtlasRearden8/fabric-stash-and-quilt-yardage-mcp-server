# fabric-stash-mcp

A local stdio MCP server for quilters and sewists whose fabric lives in bins and half-finished plans. Tools add fabric by yardage, width, color, and fiber; estimate yardage for quilt blocks; track projects and scraps; and export JSON. Stores plain local files — no network, no API keys required.

Built by Dylan Asdale (Asdale Dynamics, LLC) for beginner-friendly AI education and practical tools that the LLC can publish or sell.

## Usage

The server is a stdio MCP server. It speaks JSON-RPC 2.0 over stdin/stdout — that means you send it one line of JSON on standard input and it prints one line of JSON back on standard output. No web server, no ports, no browser needed.

The copy-paste commands below send JSON-RPC messages on stdin and show the responses on stdout. Each command starts a fresh server process, runs one tool, and exits. Your data stays on disk between commands.

First, make sure the package is installed from the project root:

```bash
pip install -e . --break-system-packages
```

Or run directly without installing:

```bash
python -m fabric_mcp.server
```

### Initialize

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' | python -m fabric_mcp.server
```

### List tools

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}' | python -m fabric_mcp.server
```

### Add a fabric (yardage, width, color, fiber)

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"add_fabric","arguments":{"fabric_id":"F1","name":"Blue Cotton","color":"blue","fiber":"cotton","width_inches":44.0,"length_yards":2.5,"notes":""}}}' | python -m fabric_mcp.server
```

### List fabrics

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"list_fabrics","arguments":{}}}' | python -m fabric_mcp.server
```

### Create a project

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"add_project","arguments":{"project_id":"P1","title":"Baby Quilt","description":"A baby quilt","status":"active"}}}' | python -m fabric_mcp.server
```

### Add a block to a project

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":6,"method":"tools/call","params":{"name":"add_block_to_project","arguments":{"project_id":"P1","block_id":"B1","name":"Nine Patch","finished_width_in":12.0,"finished_length_in":12.0,"piece_specs":[{"fabric_id":"F1","piece_count":4,"piece_width_in":4.5,"piece_length_in":4.5}]}}}' | python -m fabric_mcp.server
```

### Record a scrap

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":7,"method":"tools/call","params":{"name":"add_scrap_to_project","arguments":{"project_id":"P1","scrap_id":"SCRAP1","fabric_id":"F1","amount_yards":0.5,"notes":"leftover piece"}}}' | python -m fabric_mcp.server
```

### Estimate yardage for a block

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":8,"method":"tools/call","params":{"name":"estimate_block_yardage","arguments":{"piece_specs":[{"fabric_id":"F1","piece_count":4,"piece_width_in":4.5,"piece_length_in":4.5}],"finished_width_in":12.0}}}' | python -m fabric_mcp.server
```

### Check block availability in a project

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":9,"method":"tools/call","params":{"name":"check_block_availability","arguments":{"project_id":"P1","block_name":"Nine Patch"}}}' | python -m fabric_mcp.server
```

### Export all data as JSON

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":10,"method":"tools/call","params":{"name":"export_json","arguments":{}}}' | python -m fabric_mcp.server
```

## Tools

- `add_fabric` — add a fabric by yardage, width, color, and fiber.
- `list_fabrics` — list all fabrics in the store.
- `get_fabric` / `delete_fabric` — inspect or remove a single fabric.
- `add_project` — create a project.
- `get_project` — fetch a project.
- `add_block_to_project` — add a quilt block with piece specs to a project.
- `add_fabric_to_project` — add a fabric to a project.
- `add_scrap_to_project` — record a scrap against a fabric in a project.
- `estimate_block_yardage` — estimate yardage needed for a block given piece specs and finished width.
- `check_block_availability` — check whether a named block can be made given fabrics and scraps.
- `export_json` — export all data as one JSON document.

## Data Files (plain local)

All data lives on disk as plain JSON files. There are two real file types:

- `fabrics/<id>.json` — one per fabric, containing its fields.
- `projects/<id>.json` — one per project, containing nested arrays of fabrics, blocks, and scraps.

Scraps do **not** live in their own directory; they are entries inside each project's `scraps` array. The default layout keeps `scraps/` empty so you can grow it later if you want separate scrap files. No network access, no API keys, no external services, no accounts needed.

The data directory defaults to `~/.fabric-stash-mcp/` (on Windows `%USERPROFILE%\.fabric-stash-mcp\`). You can point the server at any directory by passing `data_dir=` when constructing a `FabricStore`. Because every write atomically flushes to disk, partial writes never corrupt anything.

## License

MIT License — see [LICENSE](LICENSE).

Copyright (c) 2026 Asdale Dynamics, LLC

Credit Asdale Dynamics, LLC
