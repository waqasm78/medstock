from pathlib import Path

import pytest

from inventory.csv_logic import HEADER

PROMPTS = Path(__file__).resolve().parent.parent / "ai" / "prompts"
NAMES = ["invoice_to_csv.md", "reorder_note.md", "weekly_expiry_summary.md"]


@pytest.mark.parametrize("name", NAMES)
def test_prompt_has_safety_wording(name):
    text = (PROMPTS / name).read_text(encoding="utf-8").lower()
    assert "use only the supplied data" in text
    assert "no medical advice" in text


def test_invoice_header_matches_import():
    lines = (PROMPTS / "invoice_to_csv.md").read_text(encoding="utf-8").splitlines()
    assert ",".join(HEADER) in lines
