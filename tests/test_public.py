from pathlib import Path

import pytest

from veera_audiences import SanitizationError, load_dataset, safe_cell

DATA = Path(__file__).resolve().parents[1] / "data"


def test_formula_cells_rejected():
    with pytest.raises(SanitizationError):
        safe_cell("=HYPERLINK('https://example.com')")


def test_dataset_loads():
    ds = load_dataset(DATA)
    assert len(ds.creators) > 350
