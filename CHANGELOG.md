# Changelog

2026-12-12 | initial build | keyless regex invoice parser -> validated double-entry ledger. Four synthetic layouts (3 supported, 1 abstained), ~20% injected wrong totals. Decimal money. Eval on held-out set (n=60): coverage 0.750, extraction 1.000 (of parsed), reconciliation recall 1.000 (8/8), 0 false positives. Gate: coverage>=0.70, extraction>=0.95, recall=1.0, fp=0. CI: lint / test (3.12+3.13) / eval gate / attribution / secrets.
