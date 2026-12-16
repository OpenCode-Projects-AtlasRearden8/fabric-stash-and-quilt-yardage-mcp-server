# GUIDE_QUICKSTART.md

# Getting Started with fabric-stash-mcp

fabric-stash-mcp is a local stdio MCP (Model Context Protocol) server built specifically for quilters and sewists who manage fabric by the yard, by width, by color, and by fiber. It lets you add fabrics to a local store, create quilt projects with blocks and piece specifications, record scraps from half-finished plans, estimate yardage for blocks, check whether you have enough material before you cut, and export everything as a single JSON document. All data lives in plain local JSON files under a hidden directory — no network calls, no API keys, no external services, no accounts. It runs as a single Python module and exposes a standard MCP interface over stdin and stdout, so it works with any MCP-compatible client or can be driven directly from the command line with simple JSON-RPC piped messages.

This guide walks you through installation, your first server run, the core workflow from fabric to project to yardage check, and where to find the data on disk. By the end you will have a working fabric stash, a project with at least one block and one scrap, a yardage estimate, a yes/no availability check, and an exported JSON snapshot. The guide assumes you are on a Unix-like system (Linux, macOS, or WSL) with Python 3.10 or newer and pip available. If you are on Windows without WSL, the same commands work inside PowerShell with minor quoting differences — see the [README](README.md) for platform notes.

---

## Why fabric-stash-mcp

Quilters and sewists live with a concrete problem: fabric lives in bins, on shelves, in tote bags, and in half-finished project plans scattered across notebooks, spreadsheets, and memory. You buy fabric by the yard from a bolt that is 44 inches wide (standard cotton) or 108 inches wide (wideback). You cut pieces for blocks — squares, rectangles, triangles — and the leftover scraps go back into the bin. When you start a new project you need to know: do I already have enough of this blue cotton for the sashing? Can I make nine patch blocks from the fat quarters I bought last month? How much backing fabric do I need for a 60 by 80 inch quilt? Spreadsheets track total yards but not width, so you cannot tell if a yard of 44 inch fabric yields the same number of 12 inch blocks as a yard of 108 inch fabric. Generic inventory apps do not understand quilt geometry — finished width, piece count, piece dimensions, seam allowance, grain direction. fabric-stash-mcp solves this by storing fabric with width and fiber, letting you define blocks with piece specifications that reference those fabrics, and computing yardage estimates that account for fabric width automatically. It also tracks scraps so you can see that the 0.4 yard remnant from the last baby quilt is actually enough for the binding on the next one.

---

## Installation

The project is a standard Python package with a `pyproject.toml` and a `src/` layout. You can install it in development mode so that the console script `fabric-stash-mcp` and the module entry point `python -m fabric_mcp.server` both work immediately. Clone or copy the project folder, then run:

```bash
cd fabric-stash-and-quilt-yardage-mcp-server
pip install -e . --break-system-packages
```

The `--break-system-packages` flag is needed on systems that enforce PEP 668 (externally managed environments). If you are in a virtual environment you can omit it. The install creates a `fabric-stash-mcp` executable on your PATH and registers the package so `python -m fabric_mcp.server` resolves to the same code. No additional dependencies are required — the server uses only the Python standard library.

If you prefer not to install, you can run the server directly from the source tree:

```bash
cd fabric-stash-and-quilt-yardage-mcp-server
python -m fabric_mcp.server
```

Either way, the server reads JSON-RPC from stdin and writes responses to stdout. It does not daemonize; it runs in the foreground until stdin closes or you send an interrupt signal.

---

## Running the Server

Start the server in one terminal:

```bash
python -m fabric_mcp.server
```

It will sit waiting for input. In another terminal, or by piping, send the `initialize` request to begin the MCP handshake. The server implements the MCP protocol version `2024-11-05` and advertises a single capability: `tools` with `listChanged` false. You can verify the handshake with this one-liner:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' | python -m fabric_mcp.server
```

You should see a response containing the server info (`name: "fabric-stash-mcp"`, `version: "1.0.0"`), the protocol version, and the capabilities object. If you see that, the server is alive and ready for tool calls.

To list the available tools, pipe the `tools/list` request:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}' | python -m fabric_mcp.server
```

The response lists eleven tools with their input schemas. The tool names are: `add_fabric`, `list_fabrics`, `get_fabric`, `delete_fabric`, `add_project`, `get_project`, `add_block_to_project`, `add_fabric_to_project`, `add_scrap_to_project`, `estimate_block_yardage`, `check_block_availability`, and `export_json`. Each tool has a description and a JSON Schema for its arguments. You can copy these schemas into your own client code or use the copy-paste commands below.

---

## Your First Fabric

The most basic operation is adding a fabric entry. A fabric has a unique `fabric_id` (you choose it), a human-readable `name`, a `color` from the predefined enum (`black`, `white`, `red`, `blue`, `green`, `yellow`, `orange`, `purple`, `pink`, `multi`), a `fiber` from the enum (`cotton`, `wool`, `silk`, `synthetic`, `linen`, `bamboo`), a `width_inches` (the bolt width — typically 44 for standard cotton, 108 for wideback), a `length_yards` (how many yards you have on hand), and optional `notes`. Let's add a blue cotton:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"add_fabric","arguments":{"fabric_id":"F1","name":"Blue Cotton","color":"blue","fiber":"cotton","width_inches":44.0,"length_yards":2.5,"notes":""}}' | python -m fabric_mcp.server
```

The response echoes the added fabric with its fields. Now list fabrics to confirm:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":4,"method":"tools/call","params":{"name":"list_fabrics","arguments":{}}}' | python -m fabric_mcp.server
```

You should see an array containing the one fabric you just added. You can add as many fabrics as you like — each gets its own JSON file under `.fabric-stash-mcp/fabrics/` in your home directory (or a custom data directory if you configure one). The data is durable across server restarts.

---

## Your First Project

A project groups fabrics, blocks, and scraps under a single title. Create one with `add_project`:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":5,"method":"tools/call","params":{"name":"add_project","arguments":{"project_id":"P1","title":"Baby Quilt","description":"A simple baby quilt using nine patch blocks","status":"active"}}}' | python -m fabric_mcp.server
```

The response confirms the project. You can retrieve it later with `get_project`:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":6,"method":"tools/call","params":{"name":"get_project","arguments":{"project_id":"P1"}}}' | python -m fabric_mcp.server
```

At this point the project has empty arrays for `fabrics`, `blocks`, and `scraps`. You will populate them next.

---

## Adding a Block with Piece Specs

A block represents a repeating unit in a quilt — for example, a nine patch block made of nine 4.5 inch squares. Each block has a unique `block_id`, a `name`, a `finished_width_in` and `finished_length_in` (the dimensions after sewing, before borders), and an array of `piece_specs`. Each piece spec references a `fabric_id`, a `piece_count` (how many of that piece in one block), and the piece dimensions in inches (`piece_width_in`, `piece_length_in`). The server uses these specs to estimate yardage and to check availability.

Let's add a nine patch block to the baby quilt project. We'll use the blue cotton fabric (F1) for all nine squares:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":7,"method":"tools/call","params":{"name":"add_block_to_project","arguments":{"project_id":"P1","block_id":"B1","name":"Nine Patch","finished_width_in":12.0,"finished_length_in":12.0,"piece_specs":[{"fabric_id":"F1","piece_count":9,"piece_width_in":4.5,"piece_length_in":4.5}]}}}' | python -m fabric_mcp.server
```

The block is now stored inside the project. You can verify by getting the project again — the `blocks` array will contain the new block with its piece specs.

---

## Recording a Scrap

Scraps are the leftovers from cutting. They matter because a half-yard remnant can often finish a binding, a small block, or a pillow back. Record a scrap with `add_scrap_to_project`:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":8,"method":"tools/call","params":{"name":"add_scrap_to_project","arguments":{"project_id":"P1","scrap_id":"SCRAP1","fabric_id":"F1","amount_yards":0.5,"notes":"leftover from baby quilt binding"}}}' | python -m fabric_mcp.server
```

The scrap is associated with the project and the fabric. When you later check availability, the server adds scrap yardage to the fabric yardage, so you see the true total on hand.

---

## Estimating Yardage for a Block

Before you cut, you want to know: how much fabric does this block need? The `estimate_block_yardage` tool takes an array of piece specs and the block's finished width, and returns a yardage estimate per fabric. The estimate is computed by summing the total area of all pieces for each fabric, dividing by the block finished width to get a length in inches, and converting to yards (36 inches per yard). This is a conservative estimate that assumes straight grain cutting with no waste — real cutting may need more.

Estimate the nine patch block we just defined:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":9,"method":"tools/call","params":{"name":"estimate_block_yardage","arguments":{"piece_specs":[{"fabric_id":"F1","piece_count":9,"piece_width_in":4.5,"piece_length_in":4.5}],"finished_width_in":12.0}}}' | python -m fabric_mcp.server
```

The response includes a `yardage_needed` object mapping fabric IDs to estimated yards, and a `total` field summing them. For nine 4.5 inch squares from 44 inch wide fabric, the estimate is roughly 0.42 yards. Compare that to the 2.5 yards you have — you have plenty.

---

## Checking Block Availability

The `check_block_availability` tool goes a step further: it looks at a specific project, finds a block by name, and compares the yardage needed against the fabrics and scraps recorded in that project. It returns `can_make` (true/false), `shortages` (a map of fabric ID to missing yards), and `available` (a map of fabric ID to total yards on hand including scraps).

Check if the nine patch block can be made with the current stash:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":10,"method":"tools/call","params":{"name":"check_block_availability","arguments":{"project_id":"P1","block_name":"Nine Patch"}}}' | python -m fabric_mcp.server
```

You should see `can_make: true` and `shortages: {}` because you have 2.5 yards of F1 plus 0.5 yards of scrap, totaling 3.0 yards available, while the block needs only about 0.42 yards. If you had added a second block that used more fabric, or reduced the fabric length, the tool would tell you exactly what you are short.

---

## Exporting All Data

At any point you can export the entire store — all fabrics, all projects with their blocks and scraps — as a single JSON document. This is useful for backup, for moving data to another machine, or for feeding into a spreadsheet or custom script.

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":11,"method":"tools/call","params":{"name":"export_json","arguments":{}}}' | python -m fabric_mcp.server
```

The response contains `fabrics` (an array of all fabric objects), `projects` (an array of all project objects with nested blocks and scraps), and an `exported_at` timestamp. The JSON is valid and can be saved to a file with `> backup.json`.

---

## Where Data Lives

All data is stored as plain JSON files under a single directory. By default this is `~/.fabric-stash-mcp/` (on Windows `%USERPROFILE%\.fabric-stash-mcp\`). The structure is:

```
.fabric-stash-mcp/
├── fabrics/
│   ├── F1.json
│   └── ...
├── projects/
│   ├── P1.json
│   └── ...
└── scraps/
    └── ... (scraps are embedded inside project files, but the directory exists for future use)
```

Each fabric file contains the fabric fields. Each project file contains the project fields plus its fabrics, blocks, and scraps arrays. You can open these files in any text editor, version them with git, or copy them to another machine and point the server at that directory by setting the data directory in code (the `FabricStore` constructor accepts a `data_dir` argument). Because the format is JSON, it is human-readable and diffable.

---

## Understanding Fabric Fields

Each fabric is stored as a JSON object with these fields. Knowing them helps you choose the right values when you add a new fabric.

- `id` — a unique string you choose. Convention in this guide is `F1`, `F2`, and so on. The id is what piece specs and scraps reference, so it must be unique within the store.
- `name` — a human-readable description, for example `"Blue Cotton"`.
- `color` — one of the enum values: `black`, `white`, `red`, `blue`, `green`, `yellow`, `orange`, `purple`, `pink`, `multi`. Use `multi` for prints, batiks, or fabrics with several colors.
- `fiber` — one of `cotton`, `wool`, `silk`, `synthetic`, `linen`, `bamboo`. This matters because fiber affects how a quilt behaves (washability, warmth, drape) and sometimes how a project is planned.
- `width_inches` — the bolt width in inches. Standard cotton bolts are 44 inches. Wideback bolts are 108 inches. This field is used by the yardage estimator to decide how many pieces a yard can yield.
- `length_yards` — the number of yards you currently have available of this fabric. If you know you have 1/2 yard and 1/4 yard, store them separately or record the total.
- `acquired_date` — when you acquired the fabric. The server sets it to now if you do not provide it.
- `notes` — free text, for example `"bought at Joann, sale"`.

For example, a fat quarter stash might look like this:

```bash
printf '%s
' '{"jsonrpc":"2.0","id":20,"method":"tools/call","params":{"name":"add_fabric","arguments":{"fabric_id":"F2","name":"Red Flannel","color":"red","fiber":"synthetic","width_inches":44.0,"length_yards":0.5,"notes":"fat quarter from July"}}}' | python -m fabric_mcp.server
```

---

## Understanding Blocks and Piece Specs

A block has these fields:

- `id` — unique block id, chosen by you (`B1`, `B2`, ...).
- `name` — human-readable, for example `"Nine Patch"`.
- `finished_width_in` — the finished width of one block, in inches. This is the width after seams are sewn. For a nine patch block made of nine 4.5 inch squares in three rows of three, the finished width is 13.5 inches (three squares across, each 4.5 inches).
- `finished_length_in` — the finished length of one block, in inches.
- `piece_specs` — a list of specs. Each spec has `fabric_id` (which fabric to use), `piece_count` (how many pieces of that size are in the block), `piece_width_in`, and `piece_length_in`.

For the nine patch, each square is 4.5 by 4.5 inches, and there are 9 of them. The finished width is 3 squares across times 4.5 = 13.5 inches. The example in the quickstart used a 12 inch finished width, which is also fine as an approximation for small blocks — the estimator only needs the finished width to convert area to yardage.

---

## A Two-Fabric Block Example

Suppose you are making a simple quilt with two block types. Block `B1` is a "Nine Patch" (nine 4.5 inch squares). Block `B2` is a "Strip" block made of four 4.5 inch strips, each 12 inches long, using a second fabric. You already have blue cotton (`F1`) with 2.5 yards and red flannel (`F2`) with 0.5 yards.

Add the second block:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":21,"method":"tools/call","params":{"name":"add_block_to_project","arguments":{"project_id":"P1","block_id":"B2","name":"Strip","finished_width_in":4.5,"finished_length_in":12.0,"piece_specs":[{"fabric_id":"F2","piece_count":4,"piece_width_in":4.5,"piece_length_in":12.0}]}}}' | python -m fabric_mcp.server
```

Now estimate the yardage for the strip block:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":22,"method":"tools/call","params":{"name":"estimate_block_yardage","arguments":{"piece_specs":[{"fabric_id":"F2","piece_count":4,"piece_width_in":4.5,"piece_length_in":12.0}],"finished_width_in":4.5}}}' | python -m fabric_mcp.server
```

The total area of the four strips is 4 times (4.5 times 12) = 216 square inches. Dividing by the finished width of 4.5 inches gives 48 inches, or about 1.33 yards. You have 0.5 yards of F2 plus 0.5 yard of scrap = 1.0 yard available, so the strip block is short by about 0.33 yards. The availability check would show a shortage for F2.

This demonstrates the key capability: the estimator uses the block's finished width to convert area into yards, so a 44 inch bolt and a 108 inch bolt with the same yardage yield different numbers of strips. That is exactly what you need when planning from a physical bin.

---

## Using Wideback

Standard cotton bolts are 44 inches wide. Wideback bolts are 108 inches wide. With the same total yardage, a 108 inch bolt can be cut into roughly 2.5 times as many strips as a 44 inch bolt for the same finished width. When you add a fabric, always record the real width. If you mis-record a 44 inch fabric as 108 inches, the yardage estimate will understate the yardage needed. When in doubt, measure the bolt at home with a ruler or a tape. The check_block_availability tool reports shortages in yards, not in pieces, so use it to compare against your physical bin quantities.

---

## Multiple Projects

Projects are independent. Creating a second project, for example `P2` for a throw pillow quilt, does not affect the first. You can add fabrics to a project explicitly with `add_fabric_to_project`. This copies the fabric into the project as well as storing it in the global fabric store. Using this tool is handy when a fabric belongs to only one project but you still want the global list to show it.

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":23,"method":"tools/call","params":{"name":"add_fabric_to_project","arguments":{"project_id":"P2","fabric_id":"F1","name":"Blue Cotton","color":"blue","fiber":"cotton","width_inches":44.0,"length_yards":1.0,"notes":""}}}' | python -m fabric_mcp.server
```

This adds the same fabric to the global store (if not already present) and lists it in the project. You can also change a project status to `completed` or `archived` with a direct file edit or via the project JSON.

---

## Checking Shortages in Detail

Suppose you forget to add enough fabric for a block. Call `check_block_availability` and inspect the `shortages` map. It lists, per fabric id, the missing yardage: `missing = needed - available`. To fix a shortage you have three options: (1) add more of that fabric to the store or project with `add_fabric` or `add_fabric_to_project`, (2) record the scrap if you can actually use an existing remnant, or (3) reduce the piece count in the block spec if the block does not need that many pieces.

The `estimate_block_yardage` output can also be compared against the `available` values from the check to see the gap. The check is the most useful because it uses the real project data, including scraps.

---

## Next Steps

You now have a working fabric stash with one fabric, one project, one block, one scrap, a yardage estimate, an availability check, and an export. The [User Guide](GUIDE_USER.md) covers every tool in detail with more complex examples — multi-fabric blocks, multiple blocks per project, using wideback fabric, managing multiple projects, and advanced yardage scenarios. The [Reference](GUIDE_REFERENCE.md) documents the JSON schema for data files, the full tool argument schemas, and the exact MCP message formats. If you want to integrate with an MCP client (such as a local LLM assistant or a custom agent), see the [README](README.md) for the exact message sequences. All local links in this guide point to files in the same repository: [README](README.md), [LICENSE](LICENSE), [User Guide](GUIDE_USER.md), [Reference](GUIDE_REFERENCE.md).

---

## Troubleshooting

- **Server exits immediately**: You probably piped input that ended. The server runs until stdin closes. Keep the pipe open or run interactively.
- **`jsonrpc` parse error**: Ensure each message is a single line of valid JSON. The examples use `printf '%s\n'` to send exactly one line.
- **Tool not found**: Check the tool name spelling — they are underscores, not hyphens (`add_fabric`, not `add-fabric`).
- **Data not persisting**: The default data directory is `~/.fabric-stash-mcp`. If you ran with a custom `data_dir` in code, look there.
- **Permission errors**: The server creates directories and files. Ensure your user can write to the home directory.

---

This quickstart is intentionally hands-on. Each command can be copied, pasted, and run in sequence. The server is stateless between invocations when piped (each pipe starts a fresh process), but the data files persist. For interactive use, run the server in one terminal and send messages from another, or use a tool like `socat` or an MCP client library to maintain a session.

Happy quilting — and may your yardage always be enough!
