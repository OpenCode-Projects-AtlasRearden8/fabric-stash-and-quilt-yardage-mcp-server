"""Tests for the FabricStore local storage."""

from __future__ import annotations

from pathlib import Path

from fabric_mcp.store import FabricStore


def test_add_and_get_fabric() -> None:
    store = FabricStore()
    store.add_fabric(
        fabric_id="F1",
        name="Blue Cotton",
        color="blue",
        fiber="cotton",
        width_inches=44.0,
        length_yards=2.5,
        notes="",
    )
    data = store.get_fabric("F1")
    assert data is not None
    assert data["id"] == "F1"
    assert data["name"] == "Blue Cotton"
    assert data["color"] == "blue"
    assert data["fiber"] == "cotton"
    assert data["width_inches"] == 44.0
    assert data["length_yards"] == 2.5


def test_list_fabrics() -> None:
    store = FabricStore()
    for i in range(3):
        store.add_fabric(
            fabric_id=f"F{i}",
            name=f"Fabric {i}",
            color="red",
            fiber="cotton",
            width_inches=44.0,
            length_yards=1.0,
        )
    all_fabrics = store.list_fabrics()
    assert len(all_fabrics) == 3
    ids = {f["id"] for f in all_fabrics}
    assert ids == {"F0", "F1", "F2"}


def test_delete_fabric() -> None:
    store = FabricStore()
    store.add_fabric(
        fabric_id="F1",
        name="Test",
        color="blue",
        fiber="cotton",
        width_inches=44.0,
        length_yards=1.0,
    )
    assert store.get_fabric("F1") is not None
    store.delete_fabric("F1")
    assert store.get_fabric("F1") is None


def test_default_data_dir() -> None:
    store = FabricStore()
    assert store.data_dir.exists()
    assert (store.data_dir / "fabrics").exists()
    assert (store.data_dir / "projects").exists()
    assert (store.data_dir / "scraps").exists()


def test_custom_data_dir() -> None:
    import tempfile
    tmpdir = Path(tempfile.mkdtemp())
    store = FabricStore(data_dir=tmpdir)
    assert store.data_dir == tmpdir
    # Clean up
    import shutil
    shutil.rmtree(tmpdir)


def test_export_json() -> None:
    import tempfile
    import shutil
    tmpdir = tempfile.mkdtemp()
    store = FabricStore(data_dir=tmpdir)
    store.add_fabric(
        fabric_id="F1",
        name="Blue Cotton",
        color="blue",
        fiber="cotton",
        width_inches=44.0,
        length_yards=2.5,
    )
    project_data = {
        "id": "P1",
        "title": "Test Project",
        "description": "",
        "status": "active",
        "created_at": "2025-01-01T00:00:00+00:00",
        "notes": "",
        "fabrics": [],
        "blocks": [],
        "scraps": [],
    }
    store._write_json(store._project_path("P1"), project_data)
    exported = store.export_json()
    assert len(exported["projects"]) == 1
    assert exported["projects"][0]["title"] == "Test Project"
    assert len(exported["fabrics"]) == 1
    shutil.rmtree(tmpdir)


def test_clear() -> None:
    store = FabricStore()
    store.add_fabric(
        fabric_id="F1",
        name="Test",
        color="blue",
        fiber="cotton",
        width_inches=44.0,
        length_yards=1.0,
    )
    store.clear()
    assert len(store.list_fabrics()) == 0
    assert len(store.list_projects()) == 0


def test_add_scrap_does_not_corrupt_project() -> None:
    store = FabricStore()
    store.add_project("P1", "Proj", status="active")
    store.add_scrap("P1", "S1", "F1", 0.5, "leftover")
    project = store.get_project("P1")
    assert project is not None
    assert project["id"] == "P1"
    assert "blocks" in project
    assert "title" in project
    assert project["scraps"][0]["id"] == "S1"

