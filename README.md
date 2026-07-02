# Web Scraper

A small Python scraper that walks the catalogue of
[books.toscrape.com](https://books.toscrape.com/) and saves the result as a clean CSV and JSON file.
The site is a sandbox built specifically for practising scraping, so there are no terms-of-service or
rate-limit concerns.

For every book it collects the title, price, currency, rating (1 to 5), availability, the product URL
and the cover image URL.

![Scraped book data opened in a spreadsheet](docs/output-main.png)

## How it works

The scraper visits the catalogue page by page. On each page it reads every book entry, pulls out the
fields and moves on to the next page until there is no "next" button left. Between requests it waits a
moment so the server isn't hammered, and it sends a descriptive User-Agent so the site owner can see
who is requesting the pages.

At the end everything is written to `output/books.csv` and `output/books.json`, and a short summary
is printed (number of books and the average price).

## Installation

Requires Python 3.10 or newer.

```powershell
cd D:\Projects\web-scraper
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

On macOS or Linux use `source venv/bin/activate` instead.

## Usage

Scrape the whole catalogue (all 50 pages, 1000 books):

```powershell
python scraper.py
```

A few options:

| Option | Meaning |
| --- | --- |
| `--pages N` | Only scrape the first N pages (handy for a quick test) |
| `--delay S` | Seconds to wait between requests (default 1.0) |
| `--out FOLDER` | Write the files into a different folder (default `output`) |

Example – a quick run over the first three pages:

```powershell
python scraper.py --pages 3
```

## Example output

`books.csv`:

```
title,price,currency,rating,availability,url,image_url
A Light in the Attic,51.77,£,3,In stock,https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html,...
Tipping the Velvet,53.74,£,1,In stock,https://books.toscrape.com/catalogue/tipping-the-velvet_999/index.html,...
```

`books.json`:

```json
[
  {
    "title": "A Light in the Attic",
    "price": 51.77,
    "currency": "£",
    "rating": 3,
    "availability": "In stock",
    "url": "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html",
    "image_url": "https://books.toscrape.com/media/cache/.../cover.jpg"
  }
]
```

Every row also carries the full product-page URL and the cover-image URL:

![Product page URLs in the output](docs/output-urls.png)

![Cover image URLs in the output](docs/output-images.png)

## Layout

```
web-scraper/
  scraper.py        the scraper
  requirements.txt
  .gitignore
  README.md
  output/           the generated CSV and JSON (created on run)
```

## Notes

The target site is a public sandbox meant for scraping practice, so this project doesn't touch any
real user data or work against a site's terms of service. The delay between requests and the
descriptive User-Agent keep the scraper well-behaved.
