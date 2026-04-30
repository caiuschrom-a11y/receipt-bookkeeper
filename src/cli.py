"""receipt-bookkeeper CLI."""

from __future__ import annotations

import json
from pathlib import Path

import click

from .export import export_qbo_csv, export_xero_csv
from .extract import Receipt, extract_from_image


@click.group()
def cli() -> None:
    """Receipt extraction + accounting export."""


@cli.command()
@click.argument("image", type=click.Path(exists=True, path_type=Path))
def extract_one(image: Path) -> None:
    """Extract a single receipt image."""
    img_bytes = image.read_bytes()
    mime = "image/png" if image.suffix.lower() == ".png" else "image/jpeg"
    r = extract_from_image(img_bytes, mime_type=mime)
    click.echo(json.dumps(r.__dict__, indent=2, default=str))


@cli.command()
@click.argument("image_dir", type=click.Path(exists=True, path_type=Path))
@click.option("--qbo-out", type=click.Path(path_type=Path))
@click.option("--xero-out", type=click.Path(path_type=Path))
def batch(image_dir: Path, qbo_out: Path | None, xero_out: Path | None) -> None:
    """Extract every image in --image-dir; export combined CSV."""
    receipts = []
    for img in sorted(list(image_dir.glob("*.jpg")) + list(image_dir.glob("*.jpeg")) + list(image_dir.glob("*.png"))):
        try:
            mime = "image/png" if img.suffix.lower() == ".png" else "image/jpeg"
            r = extract_from_image(img.read_bytes(), mime_type=mime)
            receipts.append(r)
            click.echo(f"  ✓ {img.name}: {r.merchant} ${r.total_usd:.2f}")
        except Exception as e:
            click.echo(f"  ✗ {img.name}: {e}", err=True)

    if qbo_out:
        export_qbo_csv(receipts, qbo_out)
        click.echo(f"wrote QBO CSV: {qbo_out}")
    if xero_out:
        export_xero_csv(receipts, xero_out)
        click.echo(f"wrote Xero CSV: {xero_out}")


if __name__ == "__main__":
    cli()
