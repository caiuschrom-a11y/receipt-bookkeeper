"""Export extracted receipts to CSV that QuickBooks/Xero can import."""

from __future__ import annotations

import csv
from pathlib import Path

from .extract import Receipt


# Common QBO bank-feed import column set (date / description / amount / category)
QBO_COLUMNS = ["Date", "Description", "Amount", "Category", "Tax", "Payment Method", "Notes"]


def export_qbo_csv(receipts: list[Receipt], out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(QBO_COLUMNS)
        for r in receipts:
            w.writerow([
                r.purchase_date,
                r.merchant,
                f"{r.total_usd:.2f}",
                r.expense_category,
                f"{r.tax_usd:.2f}" if r.tax_usd is not None else "",
                r.payment_method or "",
                r.notes,
            ])
    return out


XERO_COLUMNS = ["*ContactName", "*InvoiceDate", "*Description", "*Quantity", "*UnitAmount", "*AccountCode", "TaxType"]


def export_xero_csv(receipts: list[Receipt], out: Path, *,
                     account_code: str = "400") -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(XERO_COLUMNS)
        for r in receipts:
            w.writerow([
                r.merchant, r.purchase_date, r.merchant + " — receipt",
                "1", f"{r.total_usd:.2f}", account_code, "Tax Exempt",
            ])
    return out
