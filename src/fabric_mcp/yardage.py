"""Quilt block yardage estimation logic."""

from __future__ import annotations

from typing import Any


def estimate_block_yardage(piece_specs: list[dict[str, Any]],
                           finished_width_in: float) -> dict[str, float]:
    """Estimate yardage needed per fabric for a quilt block.

    Each piece spec: {fabric_id, piece_count, piece_width_in, piece_length_in}.
    Assumption: pieces arranged in rows/columns across the block width.
    """
    needs: dict[str, float] = {}
    for spec in piece_specs:
        fid = spec["fabric_id"]
        count = int(spec["piece_count"])
        pw = float(spec["piece_width_in"])
        pl = float(spec["piece_length_in"])
        if fid not in needs:
            needs[fid] = 0.0
        # Total area of pieces divided by fabric width gives yardage
        total_area_in2 = count * pw * pl
        yardage = total_area_in2 / max(finished_width_in, 1.0) / 36.0
        needs[fid] += yardage
    return needs


def estimate_block_yardage_from_project(project: dict[str, Any]) -> dict[str, float]:
    """Estimate yardage needed for a block stored in project JSON structure.

    project: {"blocks": [{"id", "name", "finished_width_in", "finished_length_in", "piece_specs"}]}
    Returns dict fabric_id -> estimated_yards.
    """
    needs: dict[str, float] = {}
    for block in project.get("blocks", []):
        finished_width = float(block.get("finished_width_in", 1.0))
        for spec in block.get("piece_specs", []):
            fid = spec["fabric_id"]
            count = int(spec.get("piece_count", 1))
            pw = float(spec.get("piece_width_in", 1.0))
            pl = float(spec.get("piece_length_in", 1.0))
            if fid not in needs:
                needs[fid] = 0.0
            total_area_in2 = count * pw * pl
            yardage = total_area_in2 / max(finished_width, 1.0) / 36.0
            needs[fid] += yardage
    return needs


def check_block_availability(project: dict[str, Any],
                             block: dict[str, Any]) -> dict[str, Any]:
    """Check whether a block can be made given project fabrics and scraps.

    Returns {"can_make": bool, "shortages": {fabric_id: missing_yards},
             "available": {fabric_id: available_yards}}.
    """
    needs = estimate_block_yardage(block.get("piece_specs", []), float(block["finished_width_in"]))
    fabrics = {f["id"]: f for f in project.get("fabrics", [])}
    scraps = {}
    for s in project.get("scraps", []):
        scraps[s["fabric_id"]] = scraps.get(s["fabric_id"], 0.0) + float(s["amount_yards"])

    available: dict[str, float] = {}
    shortages: dict[str, float] = {}
    for fid, needed in needs.items():
        avail = float(fabrics.get(fid, {}).get("length_yards", 0.0)) + scraps.get(fid, 0.0)
        available[fid] = avail
        if avail < needed:
            shortages[fid] = needed - avail

    can_make = len(shortages) == 0
    return {"can_make": can_make, "shortages": shortages, "available": available}


def estimate_block_from_pieces(project: dict[str, Any], block_name: str) -> dict[str, Any]:
    """Find a block by name and return availability check."""
    for block in project.get("blocks", []):
        if block["name"] == block_name:
            return check_block_availability(project, block)
    raise KeyError(f"Block {block_name} not found")
