# GUIDE_USER.md

# User Guide: Managing Fabric, Projects, Blocks, and Scraps

This user guide covers every tool in fabric-stash-mcp in detail, with realistic examples drawn from actual quilting and sewing workflows. It assumes you have read [Getting Started](GUIDE_QUICKSTART.md) and understand the basic concept: fabrics are added by yardage, width, color, and fiber; projects group fabrics, blocks, and scraps; blocks carry piece specifications; and scraps record leftovers for reuse. All examples are copy-pasteable shell one-liners that pipe JSON-RPC messages into `python -m fabric_mcp.server`. You can run them in order to build a complete stash, project by project, or adapt them to your own fabrics.

Fabric-stash-mcp stores data in plain JSON files under your home directory (by default `~/.fabric-stash-mcp/`). Each command in this guide sends one JSON-RPC request on stdin and prints the response on stdout. Because each pipe starts a fresh server process, the data persists across invocations even though the process does not stay running. If you prefer a long-running session, run `python -m fabric_mcp.server` in one terminal and send messages from another terminal or from an MCP client.

---

## 1. Tool Inventory

Eleven tools are available:

- `add_fabric` — add a fabric by yardage, width, color, and fiber.
- `list_fabrics` — list all fabrics.
- `get_fabric` — fetch one fabric by id.
- `delete_fabric` — remove one fabric by id.
- `add_project` — create a project.
- `get_project` — fetch one project by id.
- `add_block_to_project` — add a quilt block with piece specs to a project.
- `add_fabric_to_project` — add a fabric to a project (also stores it globally).
- `add_scrap_to_project` — record a scrap against a fabric in a project.
- `estimate_block_yardage` — estimate yardage needed for a block.
- `check_block_availability` — check if a named block can be made.
- `export_json` — export everything as one JSON document.

Each tool accepts JSON arguments as described in [Reference](GUIDE_REFERENCE.md). Below we work through each with concrete examples.

---

## 2. Adding Fabric (the core stash operation)

Use `add_fabric` to put fabric into your local store. Required fields are `fabric_id`, `name`, `color`, `fiber`, `width_inches`, and `length_yards`. Optional `notes` is free text.

Example 1: a standard cotton fat quarter.

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":101,"method":"tools/call","params":{"name":"add_fabric","arguments":{"fabric_id":"F1","name":"Blue Cotton","color":"blue","fiber":"cotton","width_inches":44.0,"length_yards":0.5,"notes":"fat quarter"}}}' | python -m fabric_mcp.server
```

Example 2: a large yardage of wideback.

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":102,"method":"tools/call","params":{"name":"add_fabric","arguments":{"fabric_id":"F2","name":"White Wideback","color":"white","fiber":"cotton","width_inches":108.0,"length_yards":3.0,"notes":"backing for twin quilt"}}}' | python -m fabric_mcp.server
```

Example 3: synthetic flannel for a baby quilt.

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":103,"method":"tools/call","params":{"name":"add_fabric","arguments":{"fabric_id":"F3","name":"Red Flannel","color":"red","fiber":"synthetic","width_inches":44.0,"length_yards":1.25,"notes":"baby quilt backing"}}}' | python -m fabric_mcp.server
```

After adding, verify with `list_fabrics`:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":104,"method":"tools/call","params":{"name":"list_fabrics","arguments":{}}}' | python -m fabric_mcp.server
```

The response is a JSON array of all fabric objects. Each object contains `id`, `name`, `color`, `fiber`, `width_inches`, `length_yards`, `acquired_date`, and `notes`. You can add as many fabrics as you need. Fabric-stash-mcp does not enforce a limit, and the data survives server restarts because every write flushes to disk immediately via an atomic write (temporary file then replace).

---

## 3. Listing, Fetching, and Deleting Fabric

`list_fabrics` takes no arguments and returns every fabric in the store. `get_fabric` takes `fabric_id` and returns that single fabric, or null if missing. `delete_fabric` takes `fabric_id` and removes the file; deletion is permanent — there is no undo.

Fetch one fabric:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":105,"method":"tools/call","params":{"name":"get_fabric","arguments":{"fabric_id":"F1"}}}' | python -m fabric_mcp.server
```

Delete one fabric (use carefully):

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":106,"method":"tools/call","params":{"name":"delete_fabric","arguments":{"fabric_id":"F1"}}}' | python -m fabric_mcp.server
```

After deletion, `get_fabric` for that id returns null. Note that deleting a fabric referenced by project blocks does not automatically clean those references — the availability check will treat the missing fabric as having zero yards. Keep ids stable so references stay valid.

---

## 4. Creating Projects

A project is the container for everything related to one quilt or sewing plan. Use `add_project` with required `project_id` and `title`. Optional fields: `description`, `status` (`active`, `completed`, `archived`), `notes`.

Example: baby quilt.

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":201,"method":"tools/call","params":{"name":"add_project","arguments":{"project_id":"P1","title":"Baby Quilt","description":"Patchwork baby quilt with nine patch blocks","status":"active"}}}' | python -m fabric_mcp.server
```

Example: throw pillow quilt.

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":202,"method":"tools/call","params":{"name":"add_project","arguments":{"project_id":"P2","title":"Throw Pillow","description":"Small quilted pillow cover","status":"active"}}}' | python -m fabric_mcp.server
```

List projects with `export_json` (there is no separate list_projects tool). Or fetch one project with `get_project`:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":203,"method":"tools/call","params":{"name":"get_project","arguments":{"project_id":"P1"}}}' | python -m fabric_mcp.server
```

The response includes `fabrics`, `blocks`, and `scraps` arrays (initially empty). You populate them next.

Projects live independently. Adding a block to P1 does not appear in P2. You can change a project's status by re-reading it, editing the `status` field in the JSON file directly under `.fabric-stash-mcp/projects/`, or by adding new projects as your stash grows.

---

## 5. Adding Blocks with Piece Specifications

`add_block_to_project` requires `project_id`, `block_id`, `name`, `finished_width_in`, `finished_length_in`, and `piece_specs`. Each piece spec is an object with `fabric_id`, `piece_count`, `piece_width_in`, `piece_length_in`.

Example: nine patch block with nine 4.5 inch squares from fabric F3 (the red flannel we added earlier). Finished width is 13.5 inches (three squares across times 4.5 inches).

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":301,"method":"tools/call","params":{"name":"add_block_to_project","arguments":{"project_id":"P1","block_id":"B1","name":"Nine Patch","finished_width_in":13.5,"finished_length_in":13.5,"piece_specs":[{"fabric_id":"F3","piece_count":9,"piece_width_in":4.5,"piece_length_in":4.5}]}}}' | python -m fabric_mcp.server
```

Example: a strip block using white wideback, four strips of 12 inches length by 4.5 inches width, finished width 4.5 inches.

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":302,"method":"tools/call","params":{"name":"add_block_to_project","arguments":{"project_id":"P1","block_id":"B2","name":"Strip","finished_width_in":4.5,"finished_length_in":12.0,"piece_specs":[{"fabric_id":"F2","piece_count":4,"piece_width_in":4.5,"piece_length_in":12.0}]}}}' | python -m fabric_mcp.server
```

Example: a block using two fabrics — a center and surrounding strips. A "log cabin center" block uses fabric F1 for the center square and fabric F3 for the surrounding strips.

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":303,"method":"tools/call","params":{"name":"add_block_to_project","arguments":{"project_id":"P2","block_id":"B3","name":"Log Cabin Center","finished_width_in":12.0,"finished_length_in":12.0,"piece_specs":[{"fabric_id":"F1","piece_count":1,"piece_width_in":4.0,"piece_length_in":4.0},{"fabric_id":"F3","piece_count":4,"piece_width_in":4.0,"piece_length_in":2.0}]}}}' | python -m fabric_mcp.server
```

The last example shows why referencing fabrics by id matters: the same block type can be built from different fabrics, and the estimator computes yardage per fabric separately.

---

## 6. Adding a Fabric to a Project

Sometimes you want to add fabric to the global store AND associate it with a project at the same time. `add_fabric_to_project` does both: it calls `add_fabric` (storing globally) and appends the fabric to the project's `fabrics` array.

Example: add cotton gingham to the baby quilt project.

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":401,"method":"tools/call","params":{"name":"add_fabric_to_project","arguments":{"project_id":"P1","fabric_id":"F4","name":"Pink Gingham","color":"pink","fiber":"cotton","width_inches":44.0,"length_yards":0.75,"notes":"baby quilt sashing"}}}' | python -m fabric_mcp.server
```

After this, F4 appears both in the global fabric list and inside project P1's `fabrics` array. Use this when the fabric belongs primarily to one project. Use `add_fabric` alone when the fabric is general stash shared across many projects.

---

## 7. Recording Scraps

Scraps are leftovers from cutting projects. Recording them matters because remnants add up. `add_scrap_to_project` requires `project_id`, `scrap_id`, `fabric_id`, and `amount_yards`. Optional `notes`.

Example: record a 0.4 yard remnant of red flannel used from the baby quilt.

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":501,"method":"tools/call","params":{"name":"add_scrap_to_project","arguments":{"project_id":"P1","scrap_id":"SCRAP1","fabric_id":"F3","amount_yards":0.4,"notes":"remnant after cutting nine patch blocks"}}}' | python -m fabric_mcp.server
```

Example: record a 0.2 yard remnant of blue cotton.

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":502,"method":"tools/call","params":{"name":"add_scrap_to_project","arguments":{"project_id":"P1","scrap_id":"SCRAP2","fabric_id":"F1","amount_yards":0.2,"notes":"trim from block assembly"}}}' | python -m fabric_mcp.server
```

Scraps accumulate inside the project's `scraps` array. Multiple scraps can reference the same fabric. When `check_block_availability` runs, it sums scraps per fabric and adds them to the fabric's `length_yards`, giving you the true total on hand. This is how you discover that the scrap bin actually has enough for a binding or a small block.

---

## 8. Estimating Yardage for a Block

`estimate_block_yardage` takes `piece_specs` and `finished_width_in` and returns yardage needed per fabric. The estimator sums each fabric's total piece area (count times width times length), divides by the finished block width to get inches of fabric length, then converts to yards (36 inches per yard). It is a conservative straight-grain estimate with no waste.

Example: estimate the nine patch block (nine 4.5 inch squares from F3, finished width 13.5 inches).

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":601,"method":"tools/call","params":{"name":"estimate_block_yardage","arguments":{"piece_specs":[{"fabric_id":"F3","piece_count":9,"piece_width_in":4.5,"piece_length_in":4.5}],"finished_width_in":13.5}}}' | python -m fabric_mcp.server
```

Total area: 9 times (4.5 times 4.5) = 182.25 square inches. Divided by 13.5 inches = 13.5 inches of length. Divided by 36 = 0.375 yards. So the nine patch block needs about 0.375 yards of F3. You have 1.25 yards, so you can make roughly three such blocks before needing more.

Example: estimate the strip block (four 4.5x12 strips from F2, finished width 4.5 inches).

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":602,"method":"tools/call","params":{"name":"estimate_block_yardage","arguments":{"piece_specs":[{"fabric_id":"F2","piece_count":4,"piece_width_in":4.5,"piece_length_in":12.0}],"finished_width_in":4.5}}}' | python -m fabric_mcp.server
```

Total area: 4 times (4.5 times 12) = 216 square inches. Divided by 4.5 = 48 inches. Divided by 36 = 1.333 yards of F2. You have 3.0 yards of F2 (wideback), so this uses less than half a yard — plenty.

Example: estimate the log cabin center block (two fabrics, finished width 12 inches).

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":603,"method":"tools/call","params":{"name":"estimate_block_yardage","arguments":{"piece_specs":[{"fabric_id":"F1","piece_count":1,"piece_width_in":4.0,"piece_length_in":4.0},{"fabric_id":"F3","piece_count":4,"piece_width_in":4.0,"piece_length_in":2.0}],"finished_width_in":12.0}}}' | python -m fabric_mcp.server
```

F1 area: 1 times (4 times 4) = 16 square inches. Divided by 12 = 1.33 inches. Divided by 36 = 0.037 yards. F3 area: 4 times (4 times 2) = 32 square inches. Divided by 12 = 2.67 inches. Divided by 36 = 0.074 yards. Total about 0.11 yards. Tiny.

This demonstrates per-fabric yardage: each fabric's estimate is independent, and you can compare each against what you have.

---

## 9. Checking Block Availability

`check_block_availability` takes `project_id` and `block_name`. It finds the block inside the project, computes yardage needed, compares against fabrics plus scraps, and returns `can_make`, `shortages`, and `available`.

Check the nine patch block in P1 (needs F3 about 0.375 yards; we have 1.25 yards plus 0.4 scrap = 1.65 yards).

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":701,"method":"tools/call","params":{"name":"check_block_availability","arguments":{"project_id":"P1","block_name":"Nine Patch"}}}' | python -m fabric_mcp.server
```

Expect `can_make: true` and `shortages: {}`.

Check the strip block (needs F2 about 1.333 yards; we have 3.0 yards wideback).

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":702,"method":"tools/call","params":{"name":"check_block_availability","arguments":{"project_id":"P1","block_name":"Strip"}}}' | python -m fabric_mcp.server
```

Expect `can_make: true`.

Now check the log cabin center block in P2. P2 has no fabrics unless we added them. Let's add fabric F1 to P2 first:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":402,"method":"tools/call","params":{"name":"add_fabric_to_project","arguments":{"project_id":"P2","fabric_id":"F1","name":"Blue Cotton","color":"blue","fiber":"cotton","width_inches":44.0,"length_yards":0.5,"notes":""}}}' | python -m fabric_mcp.server
```

Then check:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":703,"method":"tools/call","params":{"name":"check_block_availability","arguments":{"project_id":"P2","block_name":"Log Cabin Center"}}}' | python -m fabric_mcp.server
```

It needs about 0.037 yards of F1 and 0.074 yards of F3, but P2 only has F1 (0.5 yards) and no F3. So `shortages` will list F3 as missing about 0.074 yards, `available` will show F1 0.5 and F3 0, and `can_make` will be false. To fix, add F3 to P2 with `add_fabric_to_project`, or reduce the block's F3 piece count.

This tool is the heart of the planner: before you cut, call it for each block and resolve every shortage before buying fabric.

---

## 10. Exporting All Data

`export_json` takes no arguments and returns one JSON object with `fabrics`, `projects`, and `exported_at`. Use it for backup or to copy your stash between machines.

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":801,"method":"tools/call","params":{"name":"export_json","arguments":{}}}' | python -m fabric_mcp.server
```

Save the output to a file:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":802,"method":"tools/call","params":{"name":"export_json","arguments":{}}}' | python -m fabric_mcp.server > my_stash_backup.json
```

The JSON is valid and diffable. You can open `my_stash_backup.json` in any editor and see exactly what was stored: every fabric, every project, every block's piece specs, every scrap.

---

## 11. Typical End-to-End Session

Here is a full, copy-pasteable session showing a quilter planning a baby quilt from empty to a verified plan.

1. Add two fabrics:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":901,"method":"tools/call","params":{"name":"add_fabric","arguments":{"fabric_id":"F1","name":"Blue Cotton","color":"blue","fiber":"cotton","width_inches":44.0,"length_yards":2.0,"notes":"main fabric"}}}' | python -m fabric_mcp.server
printf '%s\n' '{"jsonrpc":"2.0","id":902,"method":"tools/call","params":{"name":"add_fabric","arguments":{"fabric_id":"F2","name":"White Wideback","color":"white","fiber":"cotton","width_inches":108.0,"length_yards":3.0,"notes":"backing"}}}' | python -m fabric_mcp.server
```

2. Create project:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":903,"method":"tools/call","params":{"name":"add_project","arguments":{"project_id":"P1","title":"Baby Quilt","status":"active"}}}' | python -m fabric_mcp.server
```

3. Add two fabrics to project:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":904,"method":"tools/call","params":{"name":"add_fabric_to_project","arguments":{"project_id":"P1","fabric_id":"F1","name":"Blue Cotton","color":"blue","fiber":"cotton","width_inches":44.0,"length_yards":2.0,"notes":""}}}' | python -m fabric_mcp.server
printf '%s\n' '{"jsonrpc":"2.0","id":905,"method":"tools/call","params":{"name":"add_fabric_to_project","arguments":{"project_id":"P1","fabric_id":"F2","name":"White Wideback","color":"white","fiber":"cotton","width_inches":108.0,"length_yards":3.0,"notes":""}}}' | python -m fabric_mcp.server
```

4. Add nine patch block:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":906,"method":"tools/call","params":{"name":"add_block_to_project","arguments":{"project_id":"P1","block_id":"B1","name":"Nine Patch","finished_width_in":13.5,"finished_length_in":13.5,"piece_specs":[{"fabric_id":"F1","piece_count":9,"piece_width_in":4.5,"piece_length_in":4.5}]}}}' | python -m fabric_mcp.server
```

5. Record scrap:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":907,"method":"tools/call","params":{"name":"add_scrap_to_project","arguments":{"project_id":"P1","scrap_id":"SCRAP1","fabric_id":"F1","amount_yards":0.3,"notes":"leftover from previous project"}}}' | python -m fabric_mcp.server
```

6. Estimate yardage:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":908,"method":"tools/call","params":{"name":"estimate_block_yardage","arguments":{"piece_specs":[{"fabric_id":"F1","piece_count":9,"piece_width_in":4.5,"piece_length_in":4.5}],"finished_width_in":13.5}}}' | python -m fabric_mcp.server
```

7. Check availability:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":909,"method":"tools/call","params":{"name":"check_block_availability","arguments":{"project_id":"P1","block_name":"Nine Patch"}}}' | python -m fabric_mcp.server
```

8. Export for backup:

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":910,"method":"tools/call","params":{"name":"export_json","arguments":{}}}' | python -m fabric_mcp.server > baby_quilt_backup.json
```

At the end of this session you have a verified plan: enough fabric for the nine patch block, with a recorded scrap and a backup file. Run `check_block_availability` for every block in a real quilt before you cut, and add fabric whenever `shortages` is non-empty.

---

## 12. Tips and Conventions

- Choose stable fabric ids (`F1`, `F2`, ...) and never reuse an id after deleting — old blocks may still reference it.
- Record `width_inches` accurately: 44 for standard cotton, 108 for wideback. This is what makes yardage estimates trustworthy.
- Record scraps as soon as you cut them. A 0.3 yard remnant is easier to find in this tool than in a shoebox.
- Use `add_fabric_to_project` for project-specific fabrics; use `add_fabric` for general stash.
- Call `check_block_availability` before each cutting session. `shortages: {}` means you are clear.
- Export often with `export_json` and keep a backup file outside the data directory.
- Data is plain JSON under `~/.fabric-stash-mcp/` — version it with git if you want history across computers.

## 13. Troubleshooting and Common Mistakes

Problem: a tool call returns `null` for a fabric id.  
Cause: you are asking for `F1` but you added it as `f1` or `F01`. Ids are case-sensitive strings.  
Fix: list fabrics with `list_fabrics` to confirm exact ids, then use the exact string in piece specs and scraps.

Problem: `check_block_availability` reports `can_make: false` with a shortage even though you know you have the fabric.  
Cause: the fabric is in the global store but not listed inside that project's `fabrics` array, or its width was recorded wrong. The check only looks inside the specified project.  
Fix: add the fabric to the project with `add_fabric_to_project`, or edit `length_yards` in the project JSON file under `.fabric-stash-mcp/projects/`.

Problem: the yardage estimate seems too low or too high.  
Cause: `finished_width_in` is used as the divisor for converting area to yards. If you pass the wrong finished width, the estimate shifts proportionally. Double check the block layout: finished width equals the number of columns times the finished piece width, minus seams if you account for them.  
Fix: recompute the finished width from your block diagram and pass that value.

Problem: `export_json` returns zero projects even though you added one.  
Cause: each pipe starts a fresh server process pointing at the default data directory `~/.fabric-stash-mcp`. Your project is there, but if you previously set a custom `data_dir` in code or ran from a different home directory, the files may be elsewhere.  
Fix: check `.fabric-stash-mcp/projects/` in your home directory, or run all commands from the same account.

Problem: `add_fabric` fails with a validation error about color or fiber.  
Cause: color must be one of the enum values and fiber must be one of the enum values. Typos like `cotten` or `gree` are rejected.  
Fix: use exact enum strings: `black`, `white`, `red`, `blue`, `green`, `yellow`, `orange`, `purple`, `pink`, `multi` for color; `cotton`, `wool`, `silk`, `synthetic`, `linen`, `bamboo` for fiber.

Problem: the server does not respond to a piped message.  
Cause: the message may not be valid JSON, or it may be missing `id` (a notification gets no reply), or it may be missing `method`.  
Fix: use `printf '%s
' '{"jsonrpc":"2.0","id":1,"method":"..."}'` with both `jsonrpc`, `id`, and `method` fields.

---

## 14. Advanced Yardage Scenarios

A real quilt often contains many blocks of different types. You can estimate the total yardage for a whole top by summing the per-block estimates for each shared fabric.

Suppose a lap quilt needs twelve nine patch blocks (each 0.375 yards of F1) plus four strip blocks (each 1.333 yards of F2). Total F1 needed: twelve times 0.375 = 4.5 yards. Total F2 needed: four times 1.333 = 5.33 yards. If you have 5 yards of F1 and 6 yards of F2, you are short on F1 by a quarter yard — time to buy one more cut or substitute a scrap.

The `estimate_block_yardage` tool operates on one block at a time, so for multi-block quilts you call it once per block and add the results per fabric id yourself, or write a small wrapper script that calls it for every block in a project and totals per fabric. Because `piece_specs` are plain arrays, you can also compute totals offline from an exported JSON: read each project's blocks, sum `piece_count * piece_width_in * piece_length_in` per fabric, divide by finished width and 36.

Scraps reduce what you need to buy. If your project scraps show 1 yard of F1 remaining after previous cuts, subtract that from the 4.5 yards needed and buy only 3.5 yards. This is the core value of scrap tracking: remnants you already own replace new purchases.

Wideback changes the math dramatically. A 108 inch wide backing yields roughly 2.5 times the length of a 44 inch fabric for the same yardage because the divisor (finished width) is effectively larger when pieces run across the full width. For backing fabric you usually do not piece strips side by side; you cut one length of the quilt's width. The estimator's assumption (area divided by finished width) works best for pieced blocks where pieces are laid across the block width. For backing, estimate quilt backing length as quilt length plus overhang, and compare that directly to your available yards of wideback rather than using the block estimator.

---

## 15. Managing Multiple Projects

Projects are independent containers. P1 (Baby Quilt) and P2 (Throw Pillow) do not share fabric lists unless you intentionally add the same fabric id to both. This matches real life: a fabric bought for a baby quilt stays with that project until you move it.

To move fabric between projects conceptually, add it to the new project with `add_fabric_to_project` and record that the old project used it via a scrap or a note. The global store (`list_fabrics`) shows the total you own; each project shows what is allocated to it. There is no automatic transfer — if you use 0.5 yards of F1 for P1, edit P1's `length_yards` down or add a scrap record, and add F1 to P2 with the remaining amount you intend to allocate.

Archiving: change a project's `status` to `completed` or `archived` by editing the project JSON file directly. Archived projects still appear in `export_json` but you know they are finished. You can reactivate by changing status back to `active`.

Deleting a project: remove the project JSON file from `.fabric-stash-mcp/projects/`. There is no server tool for project deletion; file-level removal is intentional so you do not lose years of records by accident.

---

## 16. Working with the Data Files Directly

All data is plain JSON under `~/.fabric-stash-mcp/`. You can open any file with a text editor:

```
~/.fabric-stash-mcp/fabrics/F1.json
~/.fabric-stash-mcp/projects/P1.json
~/.fabric-stash-mcp/scraps/SCRAP1.json
```

Fabric files contain one fabric object each. Project files contain the project object with `fabrics`, `blocks`, and `scraps` arrays nested inside. Because the format is JSON, you can:

- version the directory with `git` to track changes over time,
- copy it to another machine and run `python -m fabric_mcp.server` there to resume exactly where you left off,
- write a small script that reads all project files and prints a spreadsheet-friendly CSV of fabric by project,
- edit `length_yards` directly after a cutting session to decrement what you used.

When you edit files directly, restart the server or simply run the next pipe command — the server reads files fresh each time, so edits take effect immediately. Do not edit files while a long-running server process holds them open, because the server writes atomically (temp then replace) and concurrent edits could conflict.

---

## 17. Integrating with Other Tools

fabric-stash-mcp exposes standard MCP JSON-RPC, so any MCP-compatible client can call its tools. You can write a Python client that sends `tools/list`, then `tools/call` for each block, and renders a summary. Because input schemas are JSON Schema, you can generate client-side validation automatically.

You can also drive the server from shell scripts. A tiny bash loop could read a CSV of piece specs and call `check_block_availability` for each, printing a shopping list of shortages. Because each invocation is one pipe, scripting is straightforward: `echo '<json>' | python -m fabric_mcp.server`.

If you build a frontend (web or desktop), it can spawn the server process and speak JSON-RPC over stdio, keeping all data local to the user's machine — no cloud, no keys, no subscription.

For formal details on schemas and message formats, see [Reference](GUIDE_REFERENCE.md). For installation and first run, see [Getting Started](GUIDE_QUICKSTART.md). For the project overview, see [README](README.md) and [LICENSE](LICENSE).

For the formal JSON schema, tool argument schemas, and exact MCP message formats, see [Reference](GUIDE_REFERENCE.md). For installation and the fastest possible start, see [Getting Started](GUIDE_QUICKSTART.md). For the project overview and license, see [README](README.md) and [LICENSE](LICENSE).
