import logging
import sys

from sheets import (
    append_discoveries,
    ensure_discovery_headers,
    get_discovery_sheet,
)
from scrapers.amazon_bestsellers import fetch_all as amazon_fetch
from scrapers.snapdeal import fetch_all as snapdeal_fetch

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger("discovery")


SCRAPERS = [
    ("amazon_bestsellers", amazon_fetch),
    ("snapdeal", snapdeal_fetch),
]


# Quality filters
MIN_PRICE = 99
MIN_RATING = 3.5
SKIP_KEYWORDS = [
    "credit card",
    "gift card",
    "bill payment",
    "membership",
    "subscription",
    "amazon pay",
    "warranty",
    "fastag",
    "recharge",
    "voucher",
    "ebook",
    "kindle unlimited",
    "audible",
    "prime video",
]


def is_quality(item):
    name = (item.get("product_name") or "").lower()
    price = item.get("price", "")
    rating = item.get("rating", "")

    if not name or not item.get("image_url") or not item.get("source_link"):
        return False, "missing required field"

    try:
        price_n = float(price) if price else 0
    except (TypeError, ValueError):
        price_n = 0
    if price_n < MIN_PRICE:
        return False, f"price < {MIN_PRICE}"

    try:
        rating_n = float(rating) if rating else 0
    except (TypeError, ValueError):
        rating_n = 0
    if rating and rating_n < MIN_RATING:
        return False, f"rating < {MIN_RATING}"

    for kw in SKIP_KEYWORDS:
        if kw in name:
            return False, f"keyword '{kw}'"

    return True, ""


def run_discovery():
    log.info("discovery run start")
    sheet = get_discovery_sheet()
    ensure_discovery_headers(sheet)

    all_items = []
    for name, fn in SCRAPERS:
        try:
            items = fn()
            log.info(f"{name}: {len(items)} items raw")
            all_items.extend(items)
        except Exception:
            log.exception(f"{name} failed")

    if not all_items:
        log.warning("no items from any source")
        return 0

    before = len(all_items)
    quality_items = []
    skip_reasons = {}
    for item in all_items:
        ok, reason = is_quality(item)
        if ok:
            quality_items.append(item)
        else:
            skip_reasons[reason] = skip_reasons.get(reason, 0) + 1
    log.info(f"quality filter: kept {len(quality_items)} of {before}")
    for reason, count in sorted(skip_reasons.items(), key=lambda x: -x[1]):
        log.info(f"  skipped {count}: {reason}")

    added = append_discoveries(sheet, quality_items)
    log.info(f"appended {added} new (dedup skipped {len(quality_items) - added})")
    return added


if __name__ == "__main__":
    run_discovery()
    sys.exit(0)
