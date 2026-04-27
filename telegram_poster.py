from io import BytesIO
import requests

from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHANNEL_ID

API = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"


def send_photo(image_url, caption):
    """Send a photo to the Telegram channel.

    Tries URL-based send first (Telegram fetches the image). If that fails
    (some product CDNs block Telegram or hotlink), downloads the image
    locally and uploads as multipart.
    """
    resp = requests.post(
        f"{API}/sendPhoto",
        data={
            "chat_id": TELEGRAM_CHANNEL_ID,
            "photo": image_url,
            "caption": caption,
            "parse_mode": "HTML",
        },
        timeout=30,
    )
    if resp.ok and resp.json().get("ok"):
        return resp.json()["result"]["message_id"]

    img_resp = requests.get(
        image_url,
        timeout=30,
        headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"},
    )
    img_resp.raise_for_status()

    files = {"photo": ("product.jpg", BytesIO(img_resp.content))}
    resp2 = requests.post(
        f"{API}/sendPhoto",
        data={
            "chat_id": TELEGRAM_CHANNEL_ID,
            "caption": caption,
            "parse_mode": "HTML",
        },
        files=files,
        timeout=60,
    )
    resp2.raise_for_status()
    data = resp2.json()
    if not data.get("ok"):
        raise RuntimeError(f"Telegram error: {data}")
    return data["result"]["message_id"]
