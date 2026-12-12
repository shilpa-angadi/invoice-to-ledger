"""Deterministic synthetic invoices in three layouts, with gold structured data.

Each sample is an invoice rendered as text, the gold ``Invoice`` it was built
from, and whether the stated totals are internally consistent. A fraction of
samples have an injected arithmetic error (a wrong stated total) so the
reconciler has genuine errors to catch, not only clean invoices to pass.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from random import Random

from invled.model import Invoice, LineItem

_VENDORS = ("ACME Supplies Ltd", "Globex Corporation", "Initech LLC", "Umbrella Trading", "Soylent Foods")
_PRODUCTS = ("Widget A", "Gadget B", "Sprocket C", "Bolt D", "Flange E", "Grommet F", "Panel G", "Cable H")
_CURRENCIES = ("USD", "EUR", "GBP")
_TAX_RATES = (Decimal("0.08"), Decimal("0.20"), Decimal("0.10"))
_START = date(2023, 1, 1)


@dataclass(frozen=True)
class Sample:
    text: str
    gold: Invoice
    consistent: bool


def _money(d: Decimal) -> str:
    return f"{d:,.2f}"  # thousands separators, two decimals


def _gen_invoice(rng: Random, idx: int) -> tuple[Invoice, Decimal]:
    vendor = rng.choice(_VENDORS)
    currency = rng.choice(_CURRENCIES)
    tax_rate = rng.choice(_TAX_RATES)
    inv_date = (_START + timedelta(days=rng.randint(0, 900))).isoformat()
    n_lines = rng.randint(1, 4)
    items = []
    for _ in range(n_lines):
        qty = rng.randint(1, 20)
        price = Decimal(rng.randint(100, 25000)) / Decimal(100)  # 1.00 .. 250.00
        items.append(LineItem(rng.choice(_PRODUCTS), qty, price))
    subtotal = sum((it.amount for it in items), Decimal("0.00")).quantize(Decimal("0.01"))
    tax = (subtotal * tax_rate).quantize(Decimal("0.01"))
    total = (subtotal + tax).quantize(Decimal("0.01"))
    invoice = Invoice(
        vendor=vendor,
        invoice_no=f"INV-{1000 + idx}",
        date=inv_date,
        currency=currency,
        line_items=tuple(items),
        subtotal=subtotal,
        tax=tax,
        total=total,
    )
    return invoice, tax_rate


def _render_a(inv: Invoice, tax_rate: Decimal) -> str:
    lines = [
        inv.vendor,
        f"Invoice #: {inv.invoice_no}",
        f"Date: {inv.date}",
        f"Currency: {inv.currency}",
        "",
        "Description                 Qty    Unit Price      Amount",
    ]
    for it in inv.line_items:
        lines.append(f"{it.description:<24} {it.quantity:>6} {_money(it.unit_price):>12} {_money(it.amount):>14}")
    pct = int(tax_rate * 100)
    lines += [
        "",
        f"Subtotal: {_money(inv.subtotal)}",
        f"Tax ({pct}%): {_money(inv.tax)}",
        f"Total: {_money(inv.total)}",
    ]
    return "\n".join(lines)


def _render_b(inv: Invoice, tax_rate: Decimal) -> str:
    lines = [
        f"Bill From: {inv.vendor}",
        f"Ref No {inv.invoice_no}",
        f"Invoice Date: {inv.date}",
        f"Amounts in {inv.currency}",
        "",
        "Items:",
    ]
    for it in inv.line_items:
        lines.append(f"  {it.quantity} x {it.description} @ {_money(it.unit_price)} = {_money(it.amount)}")
    pct = int(tax_rate * 100)
    lines += ["", f"Net: {_money(inv.subtotal)}", f"VAT {pct}%: {_money(inv.tax)}", f"Amount Due: {_money(inv.total)}"]
    return "\n".join(lines)


def _render_c(inv: Invoice, tax_rate: Decimal) -> str:
    # Terser header, "Total Due" wording, tax labelled "Sales Tax".
    lines = [
        f"{inv.vendor} | Invoice {inv.invoice_no} | {inv.date} | {inv.currency}",
        "",
    ]
    for it in inv.line_items:
        lines.append(f"- {it.description}: {it.quantity} @ {_money(it.unit_price)} -> {_money(it.amount)}")
    pct = int(tax_rate * 100)
    lines += [
        "",
        f"Subtotal {_money(inv.subtotal)}",
        f"Sales Tax {pct}%: {_money(inv.tax)}",
        f"Total Due: {_money(inv.total)}",
    ]
    return "\n".join(lines)


def _render_d(inv: Invoice, tax_rate: Decimal) -> str:
    # An unsupported layout: currency as a symbol (no ISO code) and single-line totals.
    # The parser is not built for this and should abstain rather than guess.
    sym = {"USD": "$", "EUR": "€", "GBP": "£"}[inv.currency]
    lines = [f"INVOICE — {inv.vendor}", f"No {inv.invoice_no} / {inv.date}", ""]
    for it in inv.line_items:
        lines.append(f"  {it.description} ... {it.quantity} @ {sym}{_money(it.unit_price)} = {sym}{_money(it.amount)}")
    pct = int(tax_rate * 100)
    lines += [
        "",
        f"Subtotal {sym}{_money(inv.subtotal)} | Tax {pct}% {sym}{_money(inv.tax)} | Total {sym}{_money(inv.total)}",
    ]
    return "\n".join(lines)


_RENDERERS = (_render_a, _render_b, _render_c, _render_d)


def generate_dataset(*, n: int = 60, seed: int = 0, error_rate: float = 0.2) -> list[Sample]:
    """Generate n invoice samples; ~error_rate of them have a wrong stated total."""
    rng = Random(seed)
    samples: list[Sample] = []
    for idx in range(n):
        inv, tax_rate = _gen_invoice(rng, idx)
        consistent = True
        if rng.random() < error_rate:
            # Corrupt the stated total by a few units: lines/subtotal/tax stay correct.
            bad_total = (inv.total + Decimal(rng.choice((-30, -10, 7, 25)))).quantize(Decimal("0.01"))
            inv = Invoice(
                vendor=inv.vendor,
                invoice_no=inv.invoice_no,
                date=inv.date,
                currency=inv.currency,
                line_items=inv.line_items,
                subtotal=inv.subtotal,
                tax=inv.tax,
                total=bad_total,
            )
            consistent = False
        render = _RENDERERS[idx % len(_RENDERERS)]
        samples.append(Sample(text=render(inv, tax_rate), gold=inv, consistent=consistent))
    return samples
