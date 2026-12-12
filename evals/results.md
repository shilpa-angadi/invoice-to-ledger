# Results — extraction and reconciliation on the held-out set

**Data:** 60 synthetic invoices (`invled.data`, seed 7), four layouts, ~20% with an injected wrong
total. **Parser:** keyless regex (`invled.parse`). **Measured with** `uv run invled eval`; deterministic.

| metric | value |
|--------|-------|
| invoices | 60 |
| coverage (parsed, not abstained) | **0.750 (45/60)** |
| extraction accuracy (of parsed) | **1.000 (45/45)** |
| reconciliation recall (bad totals caught, of parsed) | **1.000 (8/8)** |
| false positives (clean flagged) | **0** |

## Reading the numbers

- **Coverage 0.75, not 1.0, on purpose.** The fourth layout (currency symbols, single-line totals) is
  unsupported; the parser abstains on all 15 of its invoices instead of emitting a wrong ledger.
- **Extraction 1.0 is scoped.** It is exact *on the supported layouts*, on synthetic text. It measures
  format coverage, not robustness to real scanned invoices (see README limitations).
- **Reconciliation is the safety property.** Every injected bad total among parsed invoices was caught,
  with no clean invoice wrongly flagged. The gate makes recall = 1.0 and false positives = 0 mandatory.

## Gate

`invled eval --check` fails unless coverage ≥ 0.70, extraction ≥ 0.95, reconciliation recall = 1.0 and
false positives = 0. Floors sit below the measured extraction/coverage; the reconciliation bar is
absolute. Current: **PASS**.

## A note on the clean extraction figure

A 100% number is a smell, so it is scoped rather than headlined: it is exact only on machine-generated
invoices in the three layouts the parser targets, measured on a different seed than development. The
genuine limits — the 25% abstention and zero real-world/OCR coverage — are kept visible.
