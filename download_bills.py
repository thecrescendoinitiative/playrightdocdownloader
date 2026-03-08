#!/usr/bin/env python3
"""Download a list of URLs from a CSV as PDFs using Playwright.

This script reads a CSV with at least the following columns:
- Cleaned Bill Number
- State
- Year
- Bill URL

It visits each URL with Playwright, waits for the page to load, and saves a PDF named:

    {state}.{cleaned_bill_number}.{year}.pdf

Example:
    AL.S309.2025.pdf

Usage:
    python download_bills.py --csv "AV Bill list - Cleaned Bills 3_8.csv" --outdir pdfs

Requirements:
    pip install -r requirements.txt
    playwright install
"""

import argparse
import csv
import os
import re
import sys
import time

from playwright.sync_api import sync_playwright


def sanitize_filename(value: str) -> str:
    """Create a filesystem-safe filename segment."""
    # Replace whitespace and multiple separators with a single underscore
    value = value.strip()
    value = re.sub(r"\s+", "_", value)
    # Remove any characters that are not alphanumeric, underscore, hyphen, or dot
    value = re.sub(r"[^A-Za-z0-9_.-]", "", value)
    return value


def download_pdf_from_csv(csv_path: str, out_dir: str, headless: bool = True, delay_between: float = 0.2):
    os.makedirs(out_dir, exist_ok=True)

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        required_cols = {"Cleaned Bill Number", "State", "Year", "Bill URL"}
        missing = required_cols - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"CSV is missing required columns: {sorted(missing)}")

        rows = list(reader)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        context = browser.new_context(
            viewport={"width": 1280, "height": 1024},
        )

        for idx, row in enumerate(rows, start=1):
            cleaned = row.get("Cleaned Bill Number", "").strip()
            state = row.get("State", "").strip()
            year = row.get("Year", "").strip()
            url = row.get("Bill URL", "").strip()

            if not (cleaned and state and year and url):
                print(f"Skipping row {idx}: missing required data")
                continue

            filename = f"{sanitize_filename(state)}.{sanitize_filename(cleaned)}.{sanitize_filename(year)}.pdf"
            out_path = os.path.join(out_dir, filename)

            if os.path.exists(out_path):
                print(f"[{idx}/{len(rows)}] Skipping (already exists): {filename}")
                continue

            print(f"[{idx}/{len(rows)}] Downloading: {filename}")
            page = context.new_page()

            try:
                response = page.goto(url, wait_until="networkidle", timeout=60_000)
                if response is None or not response.ok:
                    print(f"  ⚠️ Warning: unable to load URL (status={getattr(response, 'status', None)}) {url}")

                # Some pages require a short delay to ensure their dynamic content is ready.
                time.sleep(1)

                page.pdf(path=out_path, format="A4", print_background=True)
                print(f"  ✅ Saved {out_path}")

            except Exception as exc:
                print(f"  ❌ Error downloading {url}: {exc}")

            finally:
                page.close()
                time.sleep(delay_between)

        browser.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Download a list of webpages as PDFs from a CSV file")
    parser.add_argument("--csv", required=True, help="Path to the input CSV file")
    parser.add_argument("--outdir", default="pdfs", help="Directory to store generated PDFs")
    parser.add_argument("--headless", default=True, type=bool, help="Run browser in headless mode")
    parser.add_argument("--delay", type=float, default=0.2, help="Delay between downloads (seconds)")
    args = parser.parse_args(argv)

    download_pdf_from_csv(args.csv, args.outdir, headless=args.headless, delay_between=args.delay)


if __name__ == "__main__":
    main()
