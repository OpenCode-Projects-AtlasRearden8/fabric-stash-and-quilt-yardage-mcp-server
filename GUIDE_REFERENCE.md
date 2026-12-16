# GUIDE_REFERENCE.md

# Reference: Schemas, Tools, and MCP Protocol

This reference documents the JSON schemas for data files, the full argument schemas for every MCP tool, the exact MCP JSON-RPC message format, and the data file layout on disk. It is intended to be read alongside [User Guide](GUIDE_USER.md) for workflow examples and [Getting Started](GUIDE_QUICKSTART.md) for installation and first-run commands. All examples assume the server `python -m fabric_mcp.server` is running or piped.

---

## 1. JSON Schema for Data Files

All data is stored as plain JSON under the data directory (default `~/.fabric-stash-mcp/`). The directory contains three subdirectories: `fabrics/`, `projects/`, and `scraps/`. Each file is a JSON object conforming to one of three schemas: Fabric, Project, or Scrap (scraps are embedded inside project files but also exist independently).

### 1.1 Fabric Schema

```json
{
  "$id": "https://github.com/AsdaleDynamics/fabric-stash-mcp/schemas/fabric.schema.json",
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "Fabric",
  "type": "object",
  "required": ["id", "name", "color", "fiber", "width_inches", "length_yards", "acquired_date", "notes"],
  "additionalProperties": false,
  "properties": {
    "id": {
      "type": "string",
      "description": "unique identifier chosen by the user; used in piece specs and scraps"
    },
    "name": {
      "type": "string",
      "description": "human-readable name, e.g. \"Blue Cotton\""
    },
    "color": {
      "type": "string",
      "enum": ["black", "white", "red", "blue", "green", "yellow", "orange", "purple", "pink", "multi"],
      "description": "fabric color from the predefined enum"
    },
    "fiber": {
      "type": "string",
      "enum": ["cotton", "wool", "silk", "synthetic", "linen", "bamboo"],
      "description": "fiber content of the fabric"
    },
    "width_inches": {
      "type": "number",
      "minimum": 1,
      "description": "bolt width in inches; standard cotton 44, wideback 108"
    },
    "length_yards": {
      "type": "number",
      "minimum": 0,
      "description": "available yardage of this fabric"
    },
    "acquired_date": {
      "type": "string",
      "format": "date-time",
      "description": "ISO-8601 date when the fabric was acquired"
    },
    "notes": {
      "type": "string",
      "description": "free-text notes"
    }
  }
}
```

### 1.2 Project Schema

```json
{
  "$id": "https://github.com/AsdaleDynamics/fabric-stash-mcp/schemas/project.schema.json",
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "QuiltProject",
  "type": "object",
  "required": ["id", "title", "status", "created_at", "fabrics", "blocks", "scraps"],
  "additionalProperties": false,
  "properties": {
    "id": {
      "type": "string",
      "description": "unique project identifier"
    },
    "title": {
      "type": "string",
      "description": "human-readable title, e.g. \"Baby Quilt\""
    },
    "description": {
      "type": "string",
      "description": "optional project description"
    },
    "status": {
      "type": "string",
      "enum": ["active", "completed", "archived"],
      "description": "project lifecycle status"
    },
    "created_at": {
      "type": "string",
      "format": "date-time",
      "description": "ISO-8601 timestamp when the project was created"
    },
    "notes": {
      "type": "string",
      "description": "optional free-text notes"
    },
    "fabrics": {
      "type": "array",
      "description": "list of Fabric objects associated with this project",
      "items": { "$ref": "#/definitions/Fabric" }
    },
    "blocks": {
      "type": "array",
      "description": "list of QuiltBlock objects",
      "items": { "$ref": "#/definitions/QuiltBlock" }
    },
    "scraps": {
      "type": "array",
      "description": "list of scrap entries",
      "items": { "$ref": "#/definitions/ScrapEntry" }
    }
  },
  "definitions": {
    "Fabric": {
      "type": "object",
      "required": ["id", "name", "color", "fiber", "width_inches", "length_yards", "acquired_date", "notes"],
      "additionalProperties": false,
      "properties": {
        "id": { "type": "string" },
        "name": { "type": "string" },
        "color": { "type": "string", "enum": ["black", "white", "red", "blue", "green", "yellow", "orange", "purple", "pink", "multi"] },
        "fiber": { "type": "string", "enum": ["cotton", "wool", "silk", "synthetic", "linen", "bamboo"] },
        "width_inches": { "type": "number", "minimum": 1 },
        "length_yards": { "type": "number", "minimum": 0 },
        "acquired_date": { "type": "string", "format": "date-time" },
        "notes": { "type": "string" }
      }
    },
    "QuiltBlock": {
      "type": "object",
      "required": ["id", "name", "finished_width_in", "finished_length_in", "piece_specs"],
      "additionalProperties": false,
      "properties": {
        "id": { "type": "string" },
        "name": { "type": "string" },
        "finished_width_in": { "type": "number", "minimum": 0.1 },
        "finished_length_in": { "type": "number", "minimum": 0.1 },
        "piece_specs": {
          "type": "array",
          "items": {
            "type": "object",
            "required": ["fabric_id", "piece_count", "piece_width_in", "piece_length_in"],
            "additionalProperties": false,
            "properties": {
              "fabric_id": { "type": "string" },
              "piece_count": { "type": "integer", "minimum": 1 },
              "piece_width_in": { "type": "number", "minimum": 0.1 },
              "piece_length_in": { "type": "number", "minimum": 0.1 }
            }
          }
        }
      }
    },
    "ScrapEntry": {
      "type": "object",
      "required": ["id", "fabric_id", "amount_yards"],
      "additionalProperties": false,
      "properties": {
        "id": { "type": "string" },
        "fabric_id": { "type": "string" },
        "amount_yards": { "type": "number", "minimum": 0 },
        "notes": { "type": "string" }
      }
    }
  }
}
```

### 1.3 Data File Layout on Disk

Under the data directory:

```
.fabric-stash-mcp/
├── fabrics/
│   ├── F1.json
│   ├── F2.json
│   └── ...
├── projects/
│   ├── P1.json
│   ├── P2.json
│   └── ...
└── scraps/
    └── (empty — scraps are embedded inside project files)
```

- `fabrics/<id>.json`: each fabric gets its own file, so adding/removing/retrieving a single fabric is a file-level operation. The filename matches the `id` field.
- `projects/<id>.json`: each project gets its own file. The file contains the full project object with nested arrays of fabrics, blocks, and scraps. The `fabrics` array inside the project includes Fabric sub-objects (same fields as the standalone fabric file), but those are project-local copies; the authoritative global fabric data lives under `fabrics/`. This duplication makes `check_block_availability` fast — it only reads one project file rather than scanning all fabric files.
- `scraps/`: kept empty in the default layout because scraps are stored as entries inside the `scraps` array of each project JSON file. The directory exists for future expansion.

You can list all fabrics globally:

```bash
ls ~/.fabric-stash-mcp/fabrics/
```

List all projects:

```bash
ls ~/.fabric-stash-mcp/projects/
```

Each JSON file is human-readable and can be versioned with git, diffed, or edited directly. The atomic write pattern used by the server (write to `.tmp` then `rename`) ensures that power loss during a write does not corrupt data.

---

## 2. MCP JSON-RPC Protocol

The server speaks JSON-RPC 2.0 over stdio. Every message is a single line of valid JSON. The server reads lines from stdin and writes one-line responses to stdout. There is no persistent connection; each pipe starts a fresh server process. The protocol version advertised by the server is `2024-11-05`.

### 2.1 Message Structure

A JSON-RPC message has these optional keys:

- `jsonrpc` — string, must be `"2.0"` for this server
- `id` — request identifier (string or number). For notifications, this is omitted entirely (the server does not reply).
- `method` — string, the method name (request) or omitted for notifications
- `params` — object, method-specific parameters

If a message has `method` and `id`, it is a request and the server replies with a result or error. If a message has `method` but no `id`, it is a notification and the server silently ignores it. If a message has no `method`, it is treated as a response from a client (the server ignores unknown formats).

### 2.2 Response Structure

A server response for a request always includes `jsonrpc` and `id` (matching the request id), plus either `result` or nothing for notifications.

- On success: `{"jsonrpc":"2.0","id":1,"result":{...}}`
- On tool error: `{"jsonrpc":"2.0","id":1,"result":{"content":[{"type":"text","text":"Error: ..."}],"isError":true}}`

The `result` content follows the MCP convention: an array of `content` objects, each with `type` (typically `"text"`) and `text` (the payload). For tool calls, `isError` is `false` on success and `true` on failure.

### 2.3 Request/Response Sequence Examples

**Initialize** — first message from any client:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}' | python -m fabric_mcp.server
```

Server reply:

```json
{"jsonrpc":"2.0","id":1,"result":{"protocolVersion":"2024-11-05","capabilities":{"tools":{"listChanged":false},"serverInfo":{"name":"fabric-stash-mcp","version":"1.0.0"}}}}
```

**Tools/list** — after initialize, list available tools:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}' | python -m fabric_mcp.server
```

Server reply (truncated to relevant tool names):

```json
{"jsonrpc":"2.0","id":2,"result":{"tools":[{"name":"add_fabric","description":"Add a fabric entry...","inputSchema":{...}},{"name":"list_fabrics","description":"List all fabrics...","inputSchema":{"type":"object","properties":{}}},...]}}
```

**Tools/call** — invoke a tool with named arguments:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"add_fabric","arguments":{"fabric_id":"F1","name":"Blue Cotton","color":"blue","fiber":"cotton","width_inches":44.0,"length_yards":2.5,"notes":""}}' | python -m fabric_mcp.server
```

Server reply on success:

```json
{"jsonrpc":"2.0","id":3,"result":{"content":[{"type":"text","text":"{\"added\":{\"id\":\"F1\",\"name\":\"Blue Cotton\",\"color\":\"blue\",\"fiber\":\"cotton\",\"width_inches\":44.0,\"length_yards\":2.5}}"},"isError":false}}}
```

Server reply on error (e.g. missing required argument):

```json
{"jsonrpc":"2.0","id":3,"result":{"content":[{"type":"text","text":"Error: missing required argument: length_yards"}],"isError":true}}
```

**Notification** — the server does not reply:

```bash
printf '%s\n' '{"jsonrpc":"2.0","method":"notifications/initialized"}' | python -m fabric_mcp.server
```

No output (the prompt returns immediately). Notifications are used for client-initiated events that do not require a response.

**Unknown method** — server returns an error result:

```json
{"jsonrpc":"2.0","id":4,"result":{"content":[{"type":"text","text":"Unsupported method: unknown_method"}],"isError":true}}
```

The server always replies with either `result` (for recognized methods) or nothing (for notifications). It never leaves stdout hanging or closes the connection unexpectedly.

---

## 3. Tool Definitions and Argument Schemas

The server declares eleven tools with JSON Schema input validation. Below each tool's full schema and description.

### 3.1 `add_fabric`

```json
{
  "name": "add_fabric",
  "description": "Add a fabric entry to the local store. The fabric is stored globally under .fabric-stash-mcp/fabs/<id>.json.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "fabric_id": {
        "type": "string",
        "description": "unique identifier for the fabric"
      },
      "name": {
        "type": "string",
        "description": "human-readable fabric name"
      },
      "color": {
        "type": "string",
        "enum": ["black", "white", "red", "blue", "green", "yellow", "orange", "purple", "pink", "multi"],
        "description": "fabric color from the predefined enum"
      },
      "fiber": {
        "type": "string",
        "enum": ["cotton", "wool", "silk", "synthetic", "linen", "bamboo"],
        "description": "fiber content of the fabric"
      },
      "width_inches": {
        "type": "number",
        "minimum": 1,
        "description": "bolt width in inches"
      },
      "length_yards": {
        "type": "number",
        "minimum": 0,
        "description": "available yardage"
      },
      "notes": {
        "type": "string",
        "description": "optional notes"
      }
    },
    "required": ["fabric_id", "name", "color", "fiber", "width_inches", "length_yards"],
    "additionalProperties": false
  }
}
```

### 3.2 `list_fabrics`

```json
{
  "name": "list_fabrics",
  "description": "Return a JSON array of all fabric objects stored globally.",
  "inputSchema": {
    "type": "object",
    "properties": {}
  }
}
```

### 3.3 `get_fabric`

```json
{
  "name": "get_fabric",
  "description": "Return the fabric object with the given id, or null if not found.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "fabric_id": { "type": "string" }
    },
    "required": ["fabric_id"]
  }
}
```

### 3.4 `delete_fabric`

```json
{
  "name": "delete_fabric",
  "description": "Remove the fabric file with the given id. Other project references to it will result in zero yards.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "fabric_id": { "type": "string" }
    },
    "required": ["fabric_id"]
  }
}
```

### 3.5 `add_project`

```json
{
  "name": "add_project",
  "description": "Create a new project. The project id must be globally unique.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "project_id": { "type": "string", "description": "unique project identifier" },
      "title": { "type": "string", "description": "human-readable project title" },
      "description": { "type": "string", "description": "optional project description" },
      "status": {
        "type": "string",
        "enum": ["active", "completed", "archived"],
        "description": "project lifecycle status"
      },
      "notes": { "type": "string", "description": "optional free-text notes" }
    },
    "required": ["project_id", "title"],
    "additionalProperties": false
  }
}
```

### 3.6 `get_project`

```json
{
  "name": "get_project",
  "description": "Return the full project object (fabrics, blocks, scraps) for the given id.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "project_id": { "type": "string" }
    },
    "required": ["project_id"]
  }
}
```

### 3.7 `add_block_to_project`

```json
{
  "name": "add_block_to_project",
  "description": "Add a quilt block to a project. The block includes piece specs that reference fabric ids.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "project_id": { "type": "string" },
      "block_id": { "type": "string" },
      "name": { "type": "string" },
      "finished_width_in": { "type": "number" },
      "finished_length_in": { "type": "number" },
      "piece_specs": {
        "type": "array",
        "items": {
          "type": "object",
          "required": ["fabric_id", "piece_count", "piece_width_in", "piece_length_in"],
          "additionalProperties": false,
          "properties": {
            "fabric_id": { "type": "string" },
            "piece_count": { "type": "integer", "minimum": 1 },
            "piece_width_in": { "type": "number", "minimum": 0.1 },
            "piece_length_in": { "type": "number", "minimum": 0.1 }
          }
        }
      }
    },
    "required": ["project_id", "block_id", "name", "finished_width_in", "finished_length_in", "piece_specs"]
  }
}
```

### 3.8 `add_fabric_to_project`

```json
{
  "name": "add_fabric_to_project",
  "description": "Add a fabric to the project's fabrics list and also store it globally if not already present.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "project_id": { "type": "string" },
      "fabric_id": { "type": "string" },
      "name": { "type": "string" },
      "color": { "type": "string", "enum": ["black", "white", "red", "blue", "green", "yellow", "orange", "purple", "pink", "multi"] },
      "fiber": { "type": "string", "enum": ["cotton", "wool", "silk", "synthetic", "linen", "bamboo"] },
      "width_inches": { "type": "number", "minimum": 1 },
      "length_yards": { "type": "number", "minimum": 0 },
      "notes": { "type": "string" }
    },
    "required": ["project_id", "fabric_id", "name", "color", "fiber", "width_inches", "length_yards"]
  }
}
```

### 3.9 `add_scrap_to_project`

```json
{
  "name": "add_scrap_to_project",
  "description": "Record a scrap (leftover fabric piece) against a fabric in a project. Scraps are added to the project's scraps array and used by check_block_availability.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "project_id": { "type": "string" },
      "scrap_id": { "type": "string" },
      "fabric_id": { "type": "string" },
      "amount_yards": { "type": "number", "minimum": 0 },
      "notes": { "type": "string" }
    },
    "required": ["project_id", "scrap_id", "fabric_id", "amount_yards"]
  }
}
```

### 3.10 `estimate_block_yardage`

```json
{
  "name": "estimate_block_yardage",
  "description": "Estimate yardage needed for a block given piece specs and finished width. Returns yardage per fabric and a total.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "piece_specs": {
        "type": "array",
        "items": {
          "type": "object",
          "required": ["fabric_id", "piece_count", "piece_width_in", "piece_length_in"],
          "additionalProperties": false,
          "properties": {
            "fabric_id": { "type": "string" },
            "piece_count": { "type": "integer", "minimum": 1 },
            "piece_width_in": { "type": "number", "minimum": 0.1 },
            "piece_length_in": { "type": "number", "minimum": 0.1 }
          }
        }
      },
      "finished_width_in": { "type": "number" }
    },
    "required": ["piece_specs", "finished_width_in"]
  }
}
```

### 3.11 `check_block_availability`

```json
{
  "name": "check_block_availability",
  "description": "Check if a named block in a project can be made given available fabrics and scraps. Returns can_make, shortages per fabric, and available yards per fabric.",
  "inputSchema": {
    "type": "object",
    "properties": {
      "project_id": { "type": "string" },
      "block_name": { "type": "string" }
    },
    "required": ["project_id", "block_name"]
  }
}
```

### 3.12 `export_json`

```json
{
  "name": "export_json",
  "description": "Return a single JSON document containing all fabrics, all projects (with nested blocks and scraps), and an exported_at timestamp.",
  "inputSchema": {
    "type": "object",
    "properties": {}
  }
}
```

---

## 4. Data File Reference

### 4.1 Fabric File Example

Saved as `.fabric-stash-mcp/fabrics/F1.json`:

```json
{
  "id": "F1",
  "name": "Blue Cotton",
  "color": "blue",
  "fiber": "cotton",
  "width_inches": 44.0,
  "length_yards": 2.5,
  "acquired_date": "2026-12-16T17:09:27.453197+00:00",
  "notes": ""
}
```

### 4.2 Project File Example

Saved as `.fabric-stash-mcp/projects/P1.json`:

```json
{
  "id": "P1",
  "title": "Baby Quilt",
  "description": "Patchwork baby quilt with nine patch blocks",
  "status": "active",
  "created_at": "2026-12-16T17:09:27.453197+00:00",
  "notes": "",
  "fabrics": [
    {
      "id": "F1",
      "name": "Blue Cotton",
      "color": "blue",
      "fiber": "cotton",
      "width_inches": 44.0,
      "length_yards": 2.5,
      "acquired_date": "2026-12-16T17:09:27.453197+00:00",
      "notes": ""
    }
  ],
  "blocks": [
    {
      "id": "B1",
      "name": "Nine Patch",
      "finished_width_in": 13.5,
      "finished_length_in": 13.5,
      "piece_specs": [
        {
          "fabric_id": "F1",
          "piece_count": 9,
          "piece_width_in": 4.5,
          "piece_length_in": 4.5
        }
      ]
    }
  ],
  "scraps": [
    {
      "id": "SCRAP1",
      "fabric_id": "F1",
      "amount_yards": 0.3,
      "notes": "leftover from previous project"
    }
  ]
}
```

### 4.3 Scrap Embedded in Project (JSON snippet)

```json
"scraps": [
  {
    "id": "SCRAP1",
    "fabric_id": "F1",
    "amount_yards": 0.3,
    "notes": "leftover from previous project"
  }
]
```

---

## 5. Protocol Version and Capabilities

The server advertises `protocolVersion: "2024-11-05"` and capabilities `{"tools": {"listChanged": false}}`. This is the current version and may be incremented when new features are added that change tool sets. Clients should read the version on first `initialize` and treat unknown tools as absent.

---

## 6. Error Handling in RPC

If a tool call receives arguments that violate its schema (e.g. wrong enum value, missing required field, wrong type), the server catches the validation error and returns a response with `isError: true` and a text message describing the violation. Example:

```json
{"jsonrpc":"2.0","id":5,"result":{"content":[{"type":"text","text":"Validation error: color must be one of: black, white, red, blue, green, yellow, orange, purple, pink, multi"}],"isError":true}}
```

All server logic wraps handler exceptions in this same pattern, so clients can uniformly check `isError` and read `content[0].text` for details.

---


## 9. JSON Files Directly

The three top-level directories are plain text files:

- `fabrics/<id>.json` — one fabric object per file.
- `projects/<id>.json` — one project object containing nested arrays of fabrics, blocks, and scraps.
- `scraps/` — empty by default; scraps live inside project files as entries in the `scraps` array.

Each file is valid JSON and can be opened with any text editor. The server reads them atomically (write temp then rename), so partial writes never corrupt data. You may version the whole directory with git, diff between versions, or move it to another machine and re-run the server pointing at that directory.

---

For tool-by-tool examples with full JSON-RPC message sequences, see [User Guide](GUIDE_USER.md). For installation and first-run commands, see [Getting Started](GUIDE_QUICKSTART.md). For the project overview, data model, and license, see [README](README.md) and [LICENSE](LICENSE).
## 7. Integrating with an MCP Client

Any program that can speak JSON-RPC 2.0 over stdio can use this server. The integration pattern is:

1. Spawn `python -m fabric_mcp.server` as a subprocess with `stdin=PIPE, stdout=PIPE`.
2. Send the `initialize` message on stdin; read the result.
3. Send `tools/list`; read the result to discover tool names and input schemas.
4. For each tool you need, send `tools/call` with the correct `name` and `arguments` matching the schema.
5. Read the `result.content[0].text` field for the payload; check `isError` before proceeding.

Because each pipe runs a fresh process, you can either keep the server alive across many messages on the same stdin/stdout (the server reads lines until stdin closes) or start a new pipe per tool call. The former is more efficient for scripting; the latter is simpler and guarantees data freshness.

Sample Python integration skeleton:

```python
import subprocess, json

proc = subprocess.Popen(
    [sys.executable, "-m", "fabric_mcp.server"],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True
)

def send_and_recv(msg):
    proc.stdin.write(json.dumps(msg) + "\n")
    proc.stdin.flush()
    line = proc.stdout.readline()
    return json.loads(line)

# init
resp = send_and_recv({"jsonrpc":"2.0","id":1,"method":"initialize","params":{}})
print(resp["result"]["serverInfo"])

# list tools
resp = send_and_recv({"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}})
tools = resp["result"]["tools"]

# call add_fabric
resp = send_and_recv({
    "jsonrpc":"2.0","id":3,"method":"tools/call",
    "params":{"name":"add_fabric",
              "arguments":{"fabric_id":"F1","name":"Test","color":"blue","fiber":"cotton","width_inches":44.0,"length_yards":1.0}}
})
print(resp["result"]["content"][0]["text"], "- error:", resp["result"]["isError"])

proc.stdin.close()
proc.wait()
```

This pattern works for any MCP client in any language. The server is intentionally minimal — it has no networking, no API keys, no persistent session state beyond the files on disk. Integration is entirely local.

---

## 8. Quick-Reference Command Table

| Tool | Args Required | Example `arguments` |
|------|---------------|---------------------|
| `add_fabric` | `fabric_id`, `name`, `color`, `fiber`, `width_inches`, `length_yards` | `{id:"F1",name:"Blue Cotton",color:"blue",fiber:"cotton",width_inches:44.0,length_yards:2.5}` |
| `list_fabrics` | none | `{}` |
| `get_fabric` | `fabric_id` | `{fabric_id:"F1"}` |
| `delete_fabric` | `fabric_id` | `{fabric_id:"F1"}` |
| `add_project` | `project_id`, `title` | `{project_id:"P1",title:"Baby Quilt",status:"active"}` |
| `get_project` | `project_id` | `{project_id:"P1"}` |
| `add_block_to_project` | `project_id`, `block_id`, `name`, `finished_width_in`, `finished_length_in`, `piece_specs` | `{project_id:"P1",block_id:"B1",name:"Nine Patch",finished_width_in:13.5,finished_length_in:13.5,piece_specs:[{fabric_id:"F1",piece_count:9,piece_width_in:4.5,piece_length_in:4.5}]}` |
| `add_fabric_to_project` | `project_id`, `fabric_id`, `name`, `color`, `fiber`, `width_inches`, `length_yards` | `{project_id:"P1",fabric_id:"F1",name:"Blue Cotton",color:"blue",fiber:"cotton",width_inches:44.0,length_yards:2.5}` |
| `add_scrap_to_project` | `project_id`, `scrap_id`, `fabric_id`, `amount_yards` | `{project_id:"P1",scrap_id:"S1",fabric_id:"F1",amount_yards:0.3}` |
| `estimate_block_yardage` | `piece_specs`, `finished_width_in` | `{piece_specs:[{fabric_id:"F1",piece_count:9,piece_width_in:4.5,piece_length_in:4.5}],finished_width_in:13.5}` |
| `check_block_availability` | `project_id`, `block_name` | `{project_id:"P1",block_name:"Nine Patch"}` |
| `export_json` | none | `{}` |

All arguments are passed as a single JSON object via `tools/call` `params.arguments`. The server validates each argument against its schema before dispatching to the handler.

---

For tool-by-tool examples with full JSON-RPC message sequences, see [User Guide](GUIDE_USER.md). For installation and first-run commands, see [Getting Started](GUIDE_QUICKSTART.md). For the project overview, data model, and license, see [README](README.md) and [LICENSE](LICENSE).

This reference covers every schema, tool argument, and MCP message format for fabric-stash-mcp. See [User Guide](GUIDE_USER.md) for full workflow examples, [Getting Started](GUIDE_QUICKSTART.md) for installation, and [README](README.md) and [LICENSE](LICENSE) for project overview and license terms. Local links use relative filenames that resolve within the same repository.