# invoice-to-ledger

Parse invoice text into **validated double-entry ledger postings**, and measure it honestly. A
keyless, regex-based parser extracts the fields; arithmetic is reconciled (do the lines, subtotal, tax
and total agree?); and the postings are emitted only when they balance. On a layout it does not
recognise, the parser **abstains** rather than guess — a wrong ledger is worse than no ledger.

## The data

A seeded generator (`invled.data`) renders invoices in **four** layouts with gold structured data.
Three are the parser's supported styles; the fourth uses currency symbols and single-line totals and
is deliberately **unsupported**. About 20% of invoices have an **injected arithmetic error** (a wrong
stated total) so the reconciler has real errors to catch, not only clean invoices to pass.

## What it does

1. **Parse** (`invled.parse`) — format-general regexes pull vendor, invoice no, date, currency, line
   items (three line styles), subtotal, tax and total. Amounts may carry thousands separators. Missing
   required fields → `None` (abstain).
2. **Reconcile** (`invled.reconcile`) — check that line amounts sum to the subtotal and that
   subtotal + tax equals the stated total; report the specific discrepancy.
3. **Post** (`invled.ledger`) — double entry: **debit** Expenses (subtotal) and Tax Receivable (tax),
   **credit** Accounts Payable (total). The postings balance exactly when the invoice reconciles.

Money is `Decimal` throughout — never float.

## How it is measured (held-out set, n=60, seed 7)

| metric | value | meaning |
|--------|-------|---------|
| coverage | **0.750 (45/60)** | share the parser did not abstain on (the 4th layout abstains) |
| extraction accuracy | **1.000 (45/45)** | of parsed invoices, every field matches gold exactly |
| reconciliation recall | **1.000 (8/8)** | of bad-total invoices among the parsed, all were caught |
| false positives | **0** | clean invoices wrongly flagged |

The CI gate (`invled eval --check`) requires coverage ≥ 0.70, extraction ≥ 0.95, **reconciliation
recall = 1.0** and **zero false positives** — a finance tool that silently passes a bad total fails CI.

## Run it

```bash
uv sync
uv run invled sample --index 0      # a generated invoice, its parse, ledger and reconciliation
uv run invled eval                  # coverage / extraction / reconciliation
uv run invled eval --check          # the CI gate
```

## Honest limitations (written down, not hidden)

- **The 25% it abstains on is a real gap.** The fourth layout (currency symbols, single-line totals) is
  not parsed at all. Abstaining is the safe behaviour, but coverage is only 0.75 — extending the parser
  to more layouts is the obvious next work.
- **Synthetic, clean text.** These are generated invoices, not scanned PDFs. Real-world robustness —
  OCR noise, multi-page tables, rotated scans, free-form layouts — is explicitly out of scope; the
  100% extraction figure is *on the supported synthetic layouts only* and should not be read as
  real-world accuracy.
- **Reconciliation is arithmetic, not fraud detection.** It catches totals that do not add up, not
  plausible-but-wrong prices.
