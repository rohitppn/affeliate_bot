import logging
import os
import time
from datetime import datetime, timedelta

import pytz

from config import (
    ACTIVE_HOURS_END,
    ACTIVE_HOURS_START,
    POSTS_PER_DAY,
    TIMEZONE,
)
from caption import format_caption
from discovery import run_discovery
from sheets import ensure_headers, get_pending_rows, get_sheet, mark_failed, mark_posted
from telegram_poster import send_photo

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger("dripindia")

TZ = pytz.timezone(TIMEZONE)

DISCOVERY_INTERVAL_HOURS = 6
DISCOVERY_STATE_FILE = ".last_discovery"


def is_active_hours():
    return ACTIVE_HOURS_START <= datetime.now(TZ).hour < ACTIVE_HOURS_END


def post_interval_seconds():
    active_hours = ACTIVE_HOURS_END - ACTIVE_HOURS_START
    return max(60, (active_hours * 3600) // POSTS_PER_DAY)


def _read_last_discovery():
    try:
        with open(DISCOVERY_STATE_FILE) as f:
            return datetime.fromisoformat(f.read().strip())
    except Exception:
        return datetime.min


def _write_last_discovery(dt):
    try:
        with open(DISCOVERY_STATE_FILE, "w") as f:
            f.write(dt.isoformat())
    except Exception:
        log.exception("could not write discovery state file")


def maybe_run_discovery():
    last = _read_last_discovery()
    if datetime.now() - last < timedelta(hours=DISCOVERY_INTERVAL_HOURS):
        return
    log.info("running scheduled discovery")
    try:
        run_discovery()
    except Exception:
        log.exception("discovery run failed")
    _write_last_discovery(datetime.now())


def post_one(sheet, row_idx, row):
    try:
        caption = format_caption(row)
        msg_id = send_photo(row["product_image_url"], caption)
        mark_posted(sheet, row_idx, msg_id)
        log.info(f"posted row={row_idx} name={row['product_name'][:50]!r}")
        return True
    except Exception as e:
        log.exception(f"failed row={row_idx}")
        try:
            mark_failed(sheet, row_idx, str(e))
        except Exception:
            log.exception("could not write failure to sheet")
        return False


def main():
    sheet = get_sheet()
    ensure_headers(sheet)
    interval = post_interval_seconds()
    log.info(
        f"bot up · interval={interval}s · "
        f"active={ACTIVE_HOURS_START:02d}:00-{ACTIVE_HOURS_END:02d}:00 {TIMEZONE} · "
        f"target={POSTS_PER_DAY}/day"
    )

    while True:
        maybe_run_discovery()

        if not is_active_hours():
            log.info("outside active hours · sleeping 15m")
            time.sleep(15 * 60)
            continue

        pending = get_pending_rows(sheet)
        if not pending:
            log.info("no pending rows · sleeping 15m")
            time.sleep(15 * 60)
            continue

        row_idx, row = pending[0]
        post_one(sheet, row_idx, row)
        log.info(f"sleeping {interval}s until next post")
        time.sleep(interval)


if __name__ == "__main__":
    main()
