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
    ("Men T-Shirts", "https://www.snapdeal.com/products/men-apparel-tshirts?sort=sortBy:plrty"),
    ("Men Shirts", "https://www.snapdeal.com/products/men-apparel-shirts?sort=sortBy:plrty"),
    ("Men Shoes", "https://www.snapdeal.com/search?keyword=men%20shoes&sort=plrty"),
    ("Men Watches", "https://www.snapdeal.com/search?keyword=men%20watch&sort=plrty"),
    ("Women Kurtis", "https://www.snapdeal.com/search?keyword=women%20kurti&sort=plrty"),
    ("Women Tops", "https://www.snapdeal.com/search?keyword=women%20top&sort=plrty"),
    ("Women Heels", "https://www.snapdeal.com/search?keyword=women%20heels&sort=plrty"),
    ("Handbags", "https://www.snapdeal.com/search?keyword=handbag&sort=plrty"),
    ("Jewellery", "https://www.snapdeal.com/search?keyword=fashion%20jewellery&sort=plrty"),
]


def _clean_url(href):
    if not href:
        return ""
    return href.split("?")[0]


def _parse_rating(item):
    el = item.select_one("div.filled-stars[style]")
    if not el:
        return ""
    m = re.search(r"width:\s*(\d+)", el.get("style", ""))
    if m:
        return f"{round(int(m.group(1)) / 20, 1)}"
    return ""


def fetch_category(category, url):
    try:
        resp = requests.get(
            url,
            headers={"User-Agent": UA, "Accept-Language": "en-IN,en;q=0.9"},
            timeout=20,
        )
        if resp.status_code != 200:
            log.warning(f"snapdeal {category}: HTTP {resp.status_code}")
            return []
        soup = BeautifulSoup(resp.text, "lxml")
        items = soup.select("div.product-tuple-listing")
        results = []
        for item in items:
            name_el = item.select_one("p.product-title")
            price_el = item.select_one("span.product-price")
            img_el = item.select_one("img")
            link_el = item.select_one('a[href*="/product/"]')

            if not (name_el and link_el and img_el):
                continue

            results.append({
                "source": "snapdeal",
                "category": category,
                "product_name": name_el.get_text(strip=True)[:200],
                "price": parse_price(price_el.get_text(strip=True) if price_el else ""),
                "rating": _parse_rating(item),
                "reviews": "",
                "image_url": img_el.get("src", "") or img_el.get("data-src", ""),
                "source_link": _clean_url(link_el.get("href")),
            })
        return results
    except Exception:
        log.exception(f"snapdeal {category} failed")
        return []


def fetch_all():
    out = []
    for cat, url in CATEGORIES:
        log.info(f"scraping snapdeal · {cat}")
        items = fetch_category(cat, url)
        log.info(f"snapdeal · {cat}: {len(items)} items")
        out.extend(items)
        time.sleep(random.uniform(2.5, 4.5))
    return out
