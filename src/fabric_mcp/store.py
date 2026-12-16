"""Local file-based storage for fabric stash, projects, and scraps."""

from __future__ import annotations

import json
import os
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class FabricStore:
    """Plain local JSON file storage for fabric stash and quilt projects.

    Stores data under a data directory as separate JSON files:
      - fabrics/<id>.json   : one Fabric per file
      - projects/<id>.json  : one QuiltProject per file
      - scraps/<id>.json    : scrap entries
    No network access is used at any time.
    """

    def __init__(self, data_dir: str | Path | None = None) -> None:
        if data_dir is None:
            data_dir = Path.home() / ".fabric-stash-mcp"
        self.data_dir = Path(data_dir)
        self.fabrics_dir = self.data_dir / "fabrics"
        self.projects_dir = self.data_dir / "projects"
        self.scraps_dir = self.data_dir / "scraps"
        for directory in (self.data_dir, self.fabrics_dir, self.projects_dir, self.scraps_dir):
            directory.mkdir(parents=True, exist_ok=True)

    def _fabric_path(self, fabric_id: str) -> Path:
        return self.fabrics_dir / f"{fabric_id}.json"

    def _project_path(self, project_id: str) -> Path:
        return self.projects_dir / f"{project_id}.json"

    def _scrap_path(self, scrap_id: str) -> Path:
        return self.scraps_dir / f"{scrap_id}.json"

    def _write_json(self, path: Path, data: dict[str, Any]) -> None:
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, indent=2, sort_keys=True))
        tmp.replace(path)

    def add_fabric(self, fabric_id: str, name: str, color: str, fiber: str,
                   width_inches: float, length_yards: float,
                   acquired_date: str | None = None, notes: str = "") -> None:
        if acquired_date is None:
            acquired_date = datetime.now(timezone.utc).isoformat()
        data = {
            "id": fabric_id,
            "name": name,
            "color": color,
            "fiber": fiber,
            "width_inches": width_inches,
            "length_yards": length_yards,
            "acquired_date": acquired_date,
            "notes": notes,
        }
        self._write_json(self._fabric_path(fabric_id), data)

    def get_fabric(self, fabric_id: str) -> dict[str, Any] | None:
        path = self._fabric_path(fabric_id)
        if not path.exists():
            return None
        return json.loads(path.read_text())

    def list_fabrics(self) -> list[dict[str, Any]]:
        result = []
        for path in sorted(self.fabrics_dir.glob("*.json")):
            result.append(json.loads(path.read_text()))
        return result

    def delete_fabric(self, fabric_id: str) -> None:
        path = self._fabric_path(fabric_id)
        if path.exists():
            path.unlink()

    def add_project(self, project_id: str, title: str, description: str = "",
                    status: str = "active", created_at: str | None = None,
                    notes: str = "") -> None:
        if created_at is None:
            created_at = datetime.now(timezone.utc).isoformat()
        data = {
            "id": project_id,
            "title": title,
            "description": description,
            "status": status,
            "created_at": created_at,
            "notes": notes,
            "fabrics": [],
            "blocks": [],
            "scraps": [],
        }
        self._write_json(self._project_path(project_id), data)

    def get_project(self, project_id: str) -> dict[str, Any] | None:
        path = self._project_path(project_id)
        if not path.exists():
            return None
        return json.loads(path.read_text())

    def list_projects(self) -> list[dict[str, Any]]:
        result = []
        for path in sorted(self.projects_dir.glob("*.json")):
            result.append(json.loads(path.read_text()))
        return result

    def update_project_field(self, project_id: str, field: str, value: Any) -> None:
        project = self.get_project(project_id)
        if project is None:
            raise FileNotFoundError(f"Project {project_id} not found")
        project[field] = value
        self._write_json(self._project_path(project_id), project)

    def add_block_to_project(self, project_id: str, block_id: str, block_name: str,
                             finished_width_in: float, finished_length_in: float,
                             piece_specs: list[dict[str, Any]]) -> None:
        project = self.get_project(project_id)
        if project is None:
            raise FileNotFoundError(f"Project {project_id} not found")
        block = {
            "id": block_id,
            "name": block_name,
            "finished_width_in": finished_width_in,
            "finished_length_in": finished_length_in,
            "piece_specs": piece_specs,
        }
        project["blocks"].append(block)
        self._write_json(self._project_path(project_id), project)

    def associate_fabric_with_project(self, project_id: str, fabric_id: str,
                                      name: str, color: str, fiber: str,
                                      width_inches: float, length_yards: float,
                                      acquired_date: str | None = None,
                                      notes: str = "") -> None:
        project = self.get_project(project_id)
        if project is None:
            raise FileNotFoundError(f"Project {project_id} not found")
        if acquired_date is None:
            acquired_date = datetime.now(timezone.utc).isoformat()
        fabric = {
            "id": fabric_id,
            "name": name,
            "color": color,
            "fiber": fiber,
            "width_inches": width_inches,
            "length_yards": length_yards,
            "acquired_date": acquired_date,
            "notes": notes,
        }
        project["fabrics"].append(fabric)
        self._write_json(self._project_path(project_id), project)

    def add_scrap(self, project_id: str, scrap_id: str, fabric_id: str,
                  amount_yards: float, notes: str = "") -> None:
        project = self.get_project(project_id)
        if project is None:
            raise FileNotFoundError(f"Project {project_id} not found")
        scrap = {
            "id": scrap_id,
            "fabric_id": fabric_id,
            "amount_yards": amount_yards,
            "notes": notes,
        }
        project["scraps"].append(scrap)
        self._write_json(self._project_path(project_id), project)

    def export_json(self) -> dict[str, Any]:
        """Export all fabrics, projects, and scraps as a single JSON dict."""
        return {
            "fabrics": self.list_fabrics(),
            "projects": self.list_projects(),
            "exported_at": datetime.now(timezone.utc).isoformat(),
        }

    def clear(self) -> None:
        """Remove all stored data (used for testing)."""
        for directory in (self.fabrics_dir, self.projects_dir, self.scraps_dir):
            shutil.rmtree(directory, ignore_errors=True)
            directory.mkdir(parents=True, exist_ok=True)

    def reset_data_dir(self) -> None:
        shutil.rmtree(self.data_dir, ignore_errors=True)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.fabrics_dir.mkdir(parents=True, exist_ok=True)
        self.projects_dir.mkdir(parents=True, exist_ok=True)
        self.scraps_dir.mkdir(parents=True, exist_ok=True)
