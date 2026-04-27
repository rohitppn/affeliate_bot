import json
from datetime import datetime

import gspread
from google.oauth2.service_account import Credentials

from config import (
    GOOGLE_CREDENTIALS_JSON,
    GOOGLE_CREDENTIALS_PATH,
    GOOGLE_SHEET_ID,
    GOOGLE_SHEET_TAB,
)

SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

HEADERS = [
    "product_name",
    "category",
    "original_price",
    "deal_price",
    "product_image_url",
    "affiliate_link",
    "status",
    "posted_at",
    "telegram_msg_id",
    "error",
]

DISCOVERY_HEADERS = [
    "discovered_at",
    "source",
    "category",
    "product_name",
    "price",
    "rating",
    "reviews",
    "image_url",
    "source_link",
]

DISCOVERY_TAB = "Discoveries"


def _client():
    if GOOGLE_CREDENTIALS_JSON:
        info = json.loads(GOOGLE_CREDENTIALS_JSON)
        creds = Credentials.from_service_account_info(info, scopes=SCOPES)
    else:
        creds = Credentials.from_service_account_file(GOOGLE_CREDENTIALS_PATH, scopes=SCOPES)
    return gspread.authorize(creds)


def _spreadsheet():
    return _client().open_by_key(GOOGLE_SHEET_ID)


def get_sheet():
    return _spreadsheet().worksheet(GOOGLE_SHEET_TAB)


def get_discovery_sheet():
    ss = _spreadsheet()
    try:
        return ss.worksheet(DISCOVERY_TAB)
    except gspread.WorksheetNotFound:
        return ss.add_worksheet(title=DISCOVERY_TAB, rows=2000, cols=10)


def ensure_headers(sheet):
    first_row = sheet.row_values(1)
    if first_row[: len(HEADERS)] != HEADERS:
        sheet.update("A1:J1", [HEADERS])


def get_pending_rows(sheet):
    rows = sheet.get_all_records()
    pending = []
    for i, row in enumerate(rows, start=2):
        status = (row.get("status") or "").strip().lower()
        if status in ("", "pending"):
            if row.get("product_name") and row.get("affiliate_link") and row.get("product_image_url"):
                pending.append((i, row))
    return pending


def mark_posted(sheet, row_idx, msg_id):
    sheet.update(
        f"G{row_idx}:I{row_idx}",
        [["posted", datetime.now().isoformat(timespec="seconds"), str(msg_id)]],
    )


def mark_failed(sheet, row_idx, error_msg):
    sheet.update(
        f"G{row_idx}:J{row_idx}",
        [["failed", datetime.now().isoformat(timespec="seconds"), "", str(error_msg)[:300]]],
    )


def ensure_discovery_headers(sheet):
    first_row = sheet.row_values(1)
    if first_row[: len(DISCOVERY_HEADERS)] != DISCOVERY_HEADERS:
        sheet.update("A1:I1", [DISCOVERY_HEADERS])


def get_seen_links(sheet):
    try:
        col = sheet.col_values(9)
        return set(col[1:])
    except Exception:
        return set()


def append_discoveries(sheet, items):
    seen = get_seen_links(sheet)
    new_rows = []
    for item in items:
        link = item.get("source_link", "")
        if not link or link in seen:
            continue
        seen.add(link)
        new_rows.append([
            datetime.now().isoformat(timespec="seconds"),
            item.get("source", ""),
            item.get("category", ""),
            item.get("product_name", ""),
            item.get("price", ""),
            item.get("rating", ""),
            item.get("reviews", ""),
            item.get("image_url", ""),
            link,
        ])
    if new_rows:
        sheet.append_rows(new_rows, value_input_option="USER_ENTERED")
    return len(new_rows)
