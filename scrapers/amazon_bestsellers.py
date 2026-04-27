import logging
import random
import re
import time

import requests
from bs4 import BeautifulSoup

from scrapers._utils import parse_price

log = logging.getLogger(__name__)

UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
)

CATEGORIES = [
    ("Apparel", "https://www.amazon.in/gp/bestsellers/apparel/"),
    ("Shoes", "https://www.amazon.in/gp/bestsellers/shoes/"),
    ("Watches", "https://www.amazon.in/gp/bestsellers/watches/"),
    ("Bags", "https://www.amazon.in/gp/bestsellers/luggage/"),
]


def _clean_url(href):
    if not href:
        return ""
    if href.startswith("/"):
        href = "https://www.amazon.in" + href
    m = re.search(r"/dp/([A-Z0-9]{10})", href)
    if m:
        return f"https://www.amazon.in/dp/{m.group(1)}"
    return href.split("?")[0]


def _parse_rating(text):
    if not text:
        return ""
    m = re.search(r"([\d.]+)\s*out of", text)
    return m.group(1) if m else ""


def _parse_reviews(item):
    # Reviews count often appears as a span with class "a-size-small" near rating
    for el in item.select("span.a-size-small"):
        txt = el.get_text(strip=True).replace(",", "")
        if txt.isdigit():
            return txt
    return ""


def fetch_category(category, url):
    try:
        resp = requests.get(
            url,
            headers={"User-Agent": UA, "Accept-Language": "en-IN,en;q=0.9"},
            timeout=20,
        )
        if resp.status_code != 200:
            log.warning(f"amazon {category}: HTTP {resp.status_code}")
            return []
        soup = BeautifulSoup(resp.text, "lxml")
        items = soup.select("div.zg-grid-general-faceout")
        results = []
        for item in items:
            name_el = item.select_one('div[class*="p13n-sc-css-line-clamp"]')
            price_el = item.select_one(
                'span._cDEzb_p13n-sc-price_3mJ9Z, span.p13n-sc-price, span.a-color-price'
            )
            img_el = item.select_one("img")
            link_el = item.select_one('a[href*="/dp/"]')
            rating_el = item.select_one("i.a-icon-star-small span, span.a-icon-alt")

            if not (name_el and link_el and img_el):
                continue

            name = name_el.get_text(strip=True)
            name = re.sub(r"\d+\.\d+\s*out of.*$", "", name).strip()

            results.append({
                "source": "amazon",
                "category": category,
                "product_name": name[:200],
                "price": parse_price(price_el.get_text(strip=True) if price_el else ""),
                "rating": _parse_rating(rating_el.get_text(strip=True) if rating_el else ""),
                "reviews": _parse_reviews(item),
                "image_url": img_el.get("src", ""),
                "source_link": _clean_url(link_el.get("href")),
            })
        return results
    except Exception:
        log.exception(f"amazon {category} scrape failed")
        return []


def fetch_all():
    out = []
    for category, url in CATEGORIES:
        log.info(f"scraping amazon · {category}")
        items = fetch_category(category, url)
        log.info(f"amazon · {category}: {len(items)} items")
        out.extend(items)
        time.sleep(random.uniform(2.5, 4.5))
    return out
