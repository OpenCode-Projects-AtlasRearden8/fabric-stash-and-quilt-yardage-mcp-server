"""Tests for the yardage estimation module."""

from __future__ import annotations

from fabric_mcp import yardage as yardage_mod


def test_estimate_block_yardage_basic() -> None:
    piece_specs = [
        {"fabric_id": "F1", "piece_count": 4, "piece_width_in": 12.5, "piece_length_in": 12.5},
        {"fabric_id": "F2", "piece_count": 8, "piece_width_in": 6.5, "piece_length_in": 6.5},
    ]
    finished_width_in = 12.0
    needs = yardage_mod.estimate_block_yardage(piece_specs, finished_width_in)
    # 4 pieces 12.5x12.5 = 625 in^2 -> /12 = 52.08 -> /36 = 1.45 yards
    # 8 pieces 6.5x6.5 = 338 in^2 -> /12 = 28.17 -> /36 = 0.78 yards
    assert "F1" in needs
    assert "F2" in needs
    assert abs(needs["F1"] - 1.45) < 0.05
    assert abs(needs["F2"] - 0.78) < 0.05


def test_estimate_block_yardage_single_piece() -> None:
    piece_specs = [
        {"fabric_id": "F1", "piece_count": 1, "piece_width_in": 12.0, "piece_length_in": 12.0},
    ]
    finished_width_in = 12.0
    needs = yardage_mod.estimate_block_yardage(piece_specs, finished_width_in)
    # 144 in^2 -> /12 = 12 -> /36 = 0.333 yards
    assert abs(needs["F1"] - 0.333) < 0.01


def test_check_block_availability_can_make() -> None:
    project = {
        "fabrics": [
            {"id": "F1", "length_yards": 2.0},
            {"id": "F2", "length_yards": 1.0},
        ],
        "scraps": [
            {"fabric_id": "F1", "amount_yards": 0.5},
        ],
        "blocks": [
            {
                "id": "B1",
                "name": "Nine Patch",
                "finished_width_in": 12.0,
                "finished_length_in": 12.0,
                "piece_specs": [
                    {"fabric_id": "F1", "piece_count": 4, "piece_width_in": 4.0, "piece_length_in": 4.0},
                    {"fabric_id": "F2", "piece_count": 4, "piece_width_in": 4.0, "piece_length_in": 4.0},
                ],
            }
        ],
    }
    block = project["blocks"][0]
    check = yardage_mod.check_block_availability(project, block)
    assert check["can_make"] is True
    assert check["shortages"] == {}


def test_check_block_availability_shortage() -> None:
    project = {
        "fabrics": [
            {"id": "F1", "length_yards": 0.2},  # very little
        ],
        "scraps": [],
        "blocks": [
            {
                "id": "B1",
                "name": "Big Block",
                "finished_width_in": 12.0,
                "finished_length_in": 12.0,
                "piece_specs": [
                    {"fabric_id": "F1", "piece_count": 20, "piece_width_in": 4.0, "piece_length_in": 4.0},
                ],
            }
        ],
    }
    block = project["blocks"][0]
    check = yardage_mod.check_block_availability(project, block)
    assert check["can_make"] is False
    assert "F1" in check["shortages"]


def test_estimate_block_yardage_from_project() -> None:
    project = {
        "blocks": [
            {
                "id": "B1",
                "name": "Nine Patch",
                "finished_width_in": 12.0,
                "finished_length_in": 12.0,
                "piece_specs": [
                    {"fabric_id": "F1", "piece_count": 5, "piece_width_in": 4.0, "piece_length_in": 4.0},
                ],
            }
        ],
    }
    needs = yardage_mod.estimate_block_yardage_from_project(project)
    # 5 * 4 * 4 = 80 in^2 -> /12 = 6.67 -> /36 = 0.185
    assert abs(needs["F1"] - 0.185) < 0.01


def test_estimate_from_project_with_multiple_blocks() -> None:
    project = {
        "blocks": [
            {
                "id": "B1",
                "name": "Block A",
                "finished_width_in": 12.0,
                "finished_length_in": 12.0,
                "piece_specs": [
                    {"fabric_id": "F1", "piece_count": 10, "piece_width_in": 3.0, "piece_length_in": 3.0},
                ],
            },
            {
                "id": "B2",
                "name": "Block B",
                "finished_width_in": 12.0,
                "finished_length_in": 12.0,
                "piece_specs": [
                    {"fabric_id": "F1", "piece_count": 5, "piece_width_in": 4.0, "piece_length_in": 4.0},
                ],
            },
        ],
    }
    needs = yardage_mod.estimate_block_yardage_from_project(project)
    # Block A: 10*3*3=90 /12=7.5 /36=0.208
    # Block B: 5*4*4=80 /12=6.67 /36=0.185
    # Total ~0.393
    assert abs(needs["F1"] - 0.393) < 0.02


def test_check_block_availability_empty_block() -> None:
    project = {"fabrics": [], "scraps": [], "blocks": []}
    block = {"name": "Empty", "finished_width_in": 12.0, "piece_specs": []}
    check = yardage_mod.check_block_availability(project, block)
    assert check["can_make"] is True
    assert check["shortages"] == {}
