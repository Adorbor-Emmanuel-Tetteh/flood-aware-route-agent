"""Tests for src/closures.py."""
import pytest
from src.closures import pick_closed_roads

ROADS = [f"E{i}" for i in range(40)]


def test_same_seed_gives_same_closures():
    assert pick_closed_roads(ROADS, 0.2, seed=7) == pick_closed_roads(ROADS, 0.2, seed=7)


@pytest.mark.parametrize("rate, expected", [(0.0, 0), (0.1, 4), (0.2, 8), (0.3, 12)])
def test_number_closed_matches_rate(rate, expected):
    assert len(pick_closed_roads(ROADS, rate, seed=1)) == expected


def test_closed_roads_are_real_roads():
    assert pick_closed_roads(ROADS, 0.3, seed=2) <= set(ROADS)


def test_bad_rate_is_rejected():
    with pytest.raises(ValueError):
        pick_closed_roads(ROADS, 1.5, seed=1)
