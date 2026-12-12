"""Extract a structured ``Invoice`` from invoice text across the known layouts.

The parser is a set of format-general regexes, not a model: it recognises the
field labels and the three line-item styles the generator uses. Amounts may carry
thousands separators. If required fields or any line items are missing it returns
``None`` (an abstention) rather than a half-filled guess.
"""

from __future__ import annotations

import re
from decimal import Decimal

from invled.model import Invoice, LineItem

_AMT = r"[\d,]+\.\d{2}"

_LINE_PATTERNS = (
    # "  2 x Sprocket C @ 45.00 = 90.00"
    re.compile(rf"^\s*(?P<qty>\d+)\s+x\s+(?P<desc>.+?)\s+@\s+(?P<price>{_AMT})\s+=\s+{_AMT}\s*$"),
    # "- Sprocket C: 2 @ 45.00 -> 90.00"
    re.compile(rf"^-\s+(?P<desc>.+?):\s+(?P<qty>\d+)\s+@\s+(?P<price>{_AMT})\s+->\s+{_AMT}\s*$"),
    # "Widget A                 3        12.50         37.50"  (padded columns)
    re.compile(rf"^(?P<desc>.+?)\s{{2,}}(?P<qty>\d+)\s+(?P<price>{_AMT})\s+{_AMT}\s*$"),
)

_INVOICE_NO = re.compile(r"(INV-\d+)")
_DATE = re.compile(r"(\d{4}-\d{2}-\d{2})")
_CURRENCY = re.compile(r"\b(USD|EUR|GBP)\b")
_SUBTOTAL = re.compile(rf"(?:Subtotal|Net)\s*:?\s*({_AMT})")
_TAX = re.compile(rf"(?:VAT|Sales Tax|Tax)\s*\(?\s*\d+\s*%\)?\s*:?\s*({_AMT})")
_TOTAL = re.compile(rf"\b(?:Total Due|Amount Due|Total)\s*:?\s*({_AMT})")


def _money(s: str) -> Decimal:
    return Decimal(s.replace(",", ""))


def _vendor(text: str, lines: list[str]) -> str | None:
    m = re.search(r"Bill From:\s*(.+)", text)
    if m:
        return m.group(1).strip()
    m = re.match(r"(.+?)\s*\|\s*Invoice\b", lines[0]) if lines else None
    if m:
        return m.group(1).strip()
    return lines[0].strip() if lines else None


def parse_invoice(text: str) -> Invoice | None:
    lines = [ln for ln in text.splitlines() if ln.strip()]
    if not lines:
        return None

    items: list[LineItem] = []
    for ln in lines:
        for pat in _LINE_PATTERNS:
            m = pat.match(ln)
            if m:
                items.append(LineItem(m.group("desc").strip(), int(m.group("qty")), _money(m.group("price"))))
                break

    vendor = _vendor(text, lines)
    inv_no = _INVOICE_NO.search(text)
    dt = _DATE.search(text)
    cur = _CURRENCY.search(text)
    sub = _SUBTOTAL.search(text)
    tax = _TAX.search(text)
    tot = _TOTAL.search(text)

    if not (vendor and inv_no and dt and cur and sub and tax and tot and items):
        return None

    return Invoice(
        vendor=vendor,
        invoice_no=inv_no.group(1),
        date=dt.group(1),
        currency=cur.group(1),
        line_items=tuple(items),
        subtotal=_money(sub.group(1)),
        tax=_money(tax.group(1)),
        total=_money(tot.group(1)),
    )
