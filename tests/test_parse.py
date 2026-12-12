"""The parser extracts the three supported layouts and abstains on the fourth."""

from __future__ import annotations

from invled.data import generate_dataset
from invled.parse import parse_invoice


def test_supported_layouts_parse_to_gold() -> None:
    # formats a, b, c are at indices 0, 1, 2 (renderer = idx % 4)
    samples = generate_dataset(n=3, seed=0)
    for s in samples:
        parsed = parse_invoice(s.text)
        assert parsed is not None, s.text
        assert parsed == s.gold


def test_unsupported_layout_abstains() -> None:
    # index 3 uses the currency-symbol layout the parser does not support
    s = generate_dataset(n=4, seed=0)[3]
    assert parse_invoice(s.text) is None


def test_empty_text_abstains() -> None:
    assert parse_invoice("") is None
    assert parse_invoice("   \n  ") is None
