"""Data models for fabric stash and quilt yardage."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any


class FiberType(Enum):
    COTTON = "cotton"
    WOOL = "wool"
    SILK = "silk"
    SYNTHETIC = "synthetic"
    LINEN = "linen"
    BAMBOO = "bamboo"


class FabricColor(Enum):
    BLACK = "black"
    WHITE = "white"
    RED = "red"
    BLUE = "blue"
    GREEN = "green"
    YELLOW = "yellow"
    ORANGE = "orange"
    PURPLE = "purple"
    PINK = "pink"
    MULTI = "multi"


@dataclass
class Fabric:
    id: str
    name: str
    color: FabricColor
    fiber: FiberType
    width_inches: float
    length_yards: float
    acquired_date: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    notes: str = ""

    def remaining_yards(self) -> float:
        return max(0.0, self.length_yards)

    def can_cut(self, piece_length_in: float, piece_width_in: float) -> bool:
        """Check if enough fabric given width and length for a piece."""
        if piece_width_in > self.width_inches:
            return False
        # Simplified: assume length needed proportional to piece
        # In practice this depends on block geometry
        needed = piece_length_in * piece_width_in / self.width_inches
        return needed <= self.length_yards


@dataclass
class QuiltBlock:
    id: str
    name: str
    finished_width_in: float
    finished_length_in: float
    piece_specs: list[dict] = field(default_factory=list)
    # Each piece_spec: {fabric_id: str, piece_count: int, piece_width_in: float, piece_length_in: float}

    def estimate_yardage(self, fabrics: dict[str, Fabric]) -> dict[str, float]:
        """Estimate total yardage needed per fabric based on block piece specs.
        Returns dict mapping fabric_id -> estimated_yards_needed."""
        needs: dict[str, float] = {}
        for spec in self.piece_specs:
            fid = spec["fabric_id"]
            count = spec["piece_count"]
            pw = spec["piece_width_in"]
            pl = spec["piece_length_in"]
            if fid not in needs:
                needs[fid] = 0.0
            per_piece = pw * pl / max(self.finished_width_in, 1.0) * count
            needs[fid] += per_piece
        return needs


@dataclass
class QuiltProject:
    id: str
    title: str
    description: str = ""
    status: str = "active"  # active, completed, archived
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    fabrics: dict[str, Fabric] = field(default_factory=dict)
    blocks: dict[str, QuiltBlock] = field(default_factory=dict)
    scraps: dict[str, dict] = field(default_factory=dict)
    notes: str = ""

    def add_fabric(self, fabric: Fabric) -> None:
        self.fabrics[fabric.id] = fabric

    def add_block(self, block: QuiltBlock) -> None:
        self.blocks[block.id] = block

    def add_scrap(self, scrap_id: str, fabric_id: str, amount_yards: float, notes: str = "") -> None:
        self.scraps[scrap_id] = {
            "fabric_id": fabric_id,
            "amount_yards": amount_yards,
            "notes": notes,
        }

    def to_json(self) -> dict[str, Any]:
        return {
            "project": {
                "id": self.id,
                "title": self.title,
                "description": self.description,
                "status": self.status,
                "created_at": self.created_at.isoformat(),
                "fabrics": {fid: {
                    "id": f.id,
                    "name": f.name,
                    "color": f.color.value,
                    "fiber": f.fiber.value,
                    "width_inches": f.width_inches,
                    "length_yards": f.length_yards,
                    "acquired_date": f.acquired_date.isoformat(),
                    "notes": f.notes,
                } for fid, f in self.fabrics.items()},
                "blocks": {bid: {
                    "id": bid,
                    "name": b.name,
                    "finished_width_in": b.finished_width_in,
                    "finished_length_in": b.finished_length_in,
                    "piece_specs": b.piece_specs,
                } for bid, b in self.blocks.items()},
                "scraps": self.scraps,
            }
        }

    @classmethod
    def from_json(cls, data: dict[str, Any]) -> QuiltProject:
        project = cls(
            id=data["project"]["id"],
            title=data["project"]["title"],
            description=data["project"].get("description", ""),
            status=data["project"].get("status", "active"),
        )
        for fdata in data["project"].get("fabrics", []):
            fabric = Fabric(
                id=fdata["id"],
                name=fdata["name"],
                color=FabricColor(fdata["color"]),
                fiber=FiberType(fdata["fiber"]),
                width_inches=fdata["width_inches"],
                length_yards=fdata["length_yards"],
                acquired_date=datetime.fromisoformat(fdata.get("acquired_date", "")),
                notes=fdata.get("notes", ""),
            )
            project.add_fabric(fabric)
        for bdata in data["project"].get("blocks", []):
            block = QuiltBlock(
                id=bdata["id"],
                name=bdata["name"],
                finished_width_in=bdata["finished_width_in"],
                finished_length_in=bdata["finished_length_in"],
                piece_specs=bdata.get("piece_specs", []),
            )
            project.add_block(block)
        project.scraps = data["project"].get("scraps", {})
        return project
