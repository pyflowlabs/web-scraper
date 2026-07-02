"""
Web scraper for books.toscrape.com – a sandbox site made for practising scraping.

It walks the paginated catalogue, extracts a handful of fields for every book and
writes the result to a CSV file and a JSON file.

For each book it collects:
    title, price, currency, rating (1-5), availability, product URL, image URL

Usage:
    python scraper.py                 # scrape the whole catalogue (all 50 pages)
    python scraper.py --pages 3       # only the first 3 pages (quick test)
    python scraper.py --delay 0.5     # wait 0.5s between requests instead of 1s
    python scraper.py --out data      # write into the "data" folder instead of "output"
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import time
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://books.toscrape.com/"

# The rating is stored as a CSS class word ("star-rating Three"); map it to a number.
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

# A descriptive User-Agent is good manners – the site owner can see who is scraping.
HEADERS = {"User-Agent": "portfolio-demo-scraper/1.0 (learning project)"}


def parse_book(article, page_url: str) -> dict:
    """Extract the fields of a single book from one <article class="product_pod">."""
    link = article.select_one("h3 a")
    # The visible text is truncated, but the "title" attribute holds the full title.
    title = link["title"]
    url = urljoin(page_url, link["href"])

    price_text = article.select_one("p.price_color").get_text(strip=True)  # e.g. "£51.77"
    price = float(re.sub(r"[^\d.]", "", price_text))
    currency = re.sub(r"[\d.,\s]", "", price_text)  # the leftover symbol, e.g. "£"

    availability = article.select_one("p.instock.availability").get_text(strip=True)

    # The class list looks like ["star-rating", "Three"] – the second word is the rating.
    rating_classes = article.select_one("p.star-rating")["class"]
    rating_word = next((c for c in rating_classes if c != "star-rating"), "")
    rating = RATINGS.get(rating_word, 0)

    image_url = urljoin(page_url, article.select_one("img")["src"])

    return {
        "title": title,
        "price": price,
        "currency": currency,
        "rating": rating,
        "availability": availability,
        "url": url,
        "image_url": image_url,
    }


def scrape_catalogue(max_pages: int | None = None, delay: float = 1.0) -> list[dict]:
    """Walk the catalogue page by page and return a list of book dicts."""
    session = requests.Session()
    session.headers.update(HEADERS)

    books: list[dict] = []
    page = 1
    while True:
        page_url = urljoin(BASE_URL, f"catalogue/page-{page}.html")
        resp = session.get(page_url, timeout=15)
        if resp.status_code == 404:
            break  # ran past the last page
        resp.raise_for_status()

        # Parse the raw bytes so BeautifulSoup picks up the page's declared UTF-8
        # charset – using resp.text here would mangle characters like "£".
        soup = BeautifulSoup(resp.content, "html.parser")
        articles = soup.select("article.product_pod")
        if not articles:
            break

        for article in articles:
            books.append(parse_book(article, page_url))
        print(f"[INFO] Page {page}: {len(articles)} books (total {len(books)})")

        # Stop when there is no "next" button, or when the page limit is reached.
        if soup.select_one("li.next a") is None:
            break
        page += 1
        if max_pages and page > max_pages:
            break
        time.sleep(delay)  # be polite and don't hammer the server

    return books


def save_csv(books: list[dict], path: Path) -> None:
    """Write the books to a CSV file with a header row."""
    fieldnames = ["title", "price", "currency", "rating", "availability", "url", "image_url"]
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(books)


def save_json(books: list[dict], path: Path) -> None:
    """Write the books to a pretty-printed JSON file."""
    path.write_text(json.dumps(books, indent=2, ensure_ascii=False), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Scrape books.toscrape.com into CSV and JSON.")
    parser.add_argument("--pages", type=int, default=None, help="limit the number of pages (default: all)")
    parser.add_argument("--delay", type=float, default=1.0, help="seconds to wait between requests (default: 1.0)")
    parser.add_argument("--out", default="output", help="output folder (default: output)")
    args = parser.parse_args()

    print("[START] Scraping books.toscrape.com ...")
    books = scrape_catalogue(max_pages=args.pages, delay=args.delay)

    if not books:
        print("[WARN] No books found – nothing to write.")
        return

    out_dir = Path(args.out)
    out_dir.mkdir(exist_ok=True)
    csv_path = out_dir / "books.csv"
    json_path = out_dir / "books.json"
    save_csv(books, csv_path)
    save_json(books, json_path)

    # A short summary so the run is easy to sanity-check.
    avg_price = sum(b["price"] for b in books) / len(books)
    print(f"[OK] Scraped {len(books)} books.")
    print(f"     Average price: {books[0]['currency']}{avg_price:.2f}")
    print(f"     CSV : {csv_path}")
    print(f"     JSON: {json_path}")


if __name__ == "__main__":
    main()
