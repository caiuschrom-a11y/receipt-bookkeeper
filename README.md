# receipt-bookkeeper

Receipt OCR + categorization for SMBs. Customer emails receipts to a
Gmail inbox; we extract via Claude vision; export to QuickBooks /
Xero CSV import.

## Pricing

- $99/mo — up to 100 receipts/mo, weekly digest
- $199/mo — up to 500 receipts/mo, daily QBO sync
- $499/mo — up to 2,500 receipts/mo, white-glove monthly close

The cost angle: Claude vision is ~$0.01-0.03/receipt. We charge ~$1
each. 99% gross margin.

## Pipeline

```
Customer emails receipt photo → Gmail "+receipts" alias
     │
     ▼
Gmail watcher (cron / push) saves attachments to inbound/
     │
     ▼
extract.py — Claude vision → Receipt(merchant, date, total, category...)
     │
     ▼
export.py  — QBO CSV / Xero CSV / JSON
     │
     ▼
QBO / Xero bulk-import OR weekly email to bookkeeper
```

## Run

```powershell
cd C:\openclaw-products\receipt-bookkeeper
python -m venv .venv
.\.venv\Scripts\activate
pip install -e .
$env:ANTHROPIC_API_KEY="sk-ant-..."

# One-shot
bookkeeper extract-one ./receipt-walmart.jpg

# Batch a directory
bookkeeper batch ./inbound/ \
    --qbo-out ./out/qbo-2026-04.csv \
    --xero-out ./out/xero-2026-04.csv
```

## Roadmap

- [ ] Gmail watcher (Push API, no polling)
- [ ] Direct QBO API push (skip CSV import step)
- [ ] Direct Xero API push
- [ ] PDF receipts (most invoice PDFs)
- [ ] Per-customer rules ("category X = ALWAYS Travel" overrides)
- [ ] Duplicate detection across months
- [ ] Year-end Schedule C summary generator
