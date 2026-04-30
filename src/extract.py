"""Extract receipt fields from an image via Claude vision.

Output schema matches QuickBooks/Xero expense fields.
"""

from __future__ import annotations

import base64
import json
import os
from dataclasses import dataclass

import anthropic
from tenacity import retry, stop_after_attempt, wait_exponential

MODEL = "claude-haiku-4-5-20251001"


@dataclass
class Receipt:
    merchant: str
    purchase_date: str       # ISO YYYY-MM-DD
    total_usd: float
    tax_usd: float | None
    payment_method: str | None    # "credit_card_last4_1234" / "cash" / null
    line_items: list[dict[str, str]]   # [{"description": "...", "amount": "..."}]
    expense_category: str           # heuristic guess: meals, travel, supplies, software, ...
    notes: str = ""


PROMPT = """Extract structured data from this receipt image.

Output STRICT JSON:
{
  "merchant": "string",
  "purchase_date": "YYYY-MM-DD",
  "total_usd": number,
  "tax_usd": number or null,
  "payment_method": "credit_card_last4_XXXX | cash | null",
  "line_items": [{"description": "...", "amount": "..."}],
  "expense_category": "meals|travel|supplies|software|fuel|utilities|professional|other",
  "notes": "anything unusual"
}

Rules:
- If a field isn't visible/legible, use null. NEVER guess.
- Currency: assume USD unless visible.
- Date: ISO format. If only month-day shown, assume current year.
- Category heuristics:
  meals = restaurants, cafes, food delivery
  travel = airfare, hotels, rideshare, gas (also "fuel")
  supplies = office supplies, hardware
  software = SaaS subscriptions
  utilities = phone, internet
  professional = legal, accounting, consulting
  other = anything that doesn't fit
"""


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=4))
def extract_from_image(image_bytes: bytes, *, mime_type: str = "image/jpeg",
                        api_key: str | None = None) -> Receipt:
    api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY not set")
    client = anthropic.Anthropic(api_key=api_key)

    b64 = base64.standard_b64encode(image_bytes).decode("ascii")
    resp = client.messages.create(
        model=MODEL, max_tokens=1500,
        system=[{"type": "text", "text": PROMPT, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content": [
            {"type": "image", "source": {"type": "base64", "media_type": mime_type, "data": b64}},
            {"type": "text", "text": "Extract this receipt."},
        ]}],
    )
    text = resp.content[0].text.strip()
    if text.startswith("```"):
        text = text.strip("`").lstrip("json").strip()
    data = json.loads(text)
    return Receipt(
        merchant=str(data.get("merchant", "")),
        purchase_date=str(data.get("purchase_date", "")),
        total_usd=float(data.get("total_usd", 0.0)),
        tax_usd=float(data["tax_usd"]) if data.get("tax_usd") is not None else None,
        payment_method=data.get("payment_method"),
        line_items=list(data.get("line_items", []) or []),
        expense_category=str(data.get("expense_category", "other")),
        notes=str(data.get("notes", ""))[:300],
    )
