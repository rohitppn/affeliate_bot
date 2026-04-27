import html
import random

from config import CHANNEL_NAME


def _clean_price(value):
    if value is None:
        return ""
    s = str(value).strip()
    for ch in ["₹", "Rs.", "Rs", "INR", ",", " "]:
        s = s.replace(ch, "")
    return s.strip()


def _calc_discount(orig, deal):
    try:
        o = float(orig)
        d = float(deal)
        if o <= 0 or d >= o:
            return None
        return int(round((o - d) / o * 100))
    except (TypeError, ValueError):
        return None


def _link(url):
    safe = html.escape(url, quote=True)
    visible = html.escape(url)
    return f'<a href="{safe}">{visible}</a>'


def _t_steal_alert(name, cat, orig, deal, discount, link):
    out = ["⚡ <b>STEAL ALERT</b> ⚡", "", f"🔥 <b>{name}</b>"]
    if cat:
        out.append(f"<i>#{cat}</i>")
    out.append("")
    if discount:
        out.append(f"❌ MRP: ₹{orig}")
        out.append(f"🔥 Now: <b>₹{deal}</b> ({discount}% OFF)")
    elif deal:
        out.append(f"💰 Price: <b>₹{deal}</b>")
    out += ["", f"🛒 Cop now → {_link(link)}", "", "Stock low, don't sleep on this 👀",
            f"📌 @{CHANNEL_NAME} · Drip Fashion"]
    return "\n".join(out)


def _t_drip_drop(name, cat, orig, deal, discount, link):
    out = ["✨ <b>Drip Drop of the day</b> ✨", "", f"👕 <b>{name}</b>"]
    if cat:
        out.append(f"<i>#{cat}</i>")
    out.append("")
    if discount:
        out.append(f"💸 ₹{orig} → <b>₹{deal}</b> · save {discount}%")
    elif deal:
        out.append(f"💰 Just <b>₹{deal}</b>")
    out += ["", f"🛒 {_link(link)}", "", "Slay the budget 💅",
            f"📌 @{CHANNEL_NAME} · Drip Fashion"]
    return "\n".join(out)


def _t_loot_loot(name, cat, orig, deal, discount, link):
    out = ["🚨 <b>LOOT LOOT LOOT</b> 🚨", "", f"<b>{name}</b>"]
    if cat:
        out.append(f"<i>#{cat}</i>")
    out.append("")
    if discount:
        out.append(f"MRP <s>₹{orig}</s>")
        out.append(f"Aaj sirf <b>₹{deal}</b> 🤯")
        out.append(f"💥 {discount}% OFF")
    elif deal:
        out.append(f"Sirf <b>₹{deal}</b> 🤯")
    out += ["", "Grab fast 👇", f"🛒 {_link(link)}", "",
            f"📌 @{CHANNEL_NAME} · Drip Fashion"]
    return "\n".join(out)


def _t_style_file(name, cat, orig, deal, discount, link):
    cat_tag = f"#{cat}" if cat else "DailyDrop"
    out = [f"👗 <b>Style File</b> · <i>{cat_tag}</i>", "", f"<b>{name}</b>", ""]
    if discount:
        out.append(f"Was ₹{orig} · Now <b>₹{deal}</b>")
        out.append(f"You save {discount}%")
    elif deal:
        out.append(f"Now: <b>₹{deal}</b>")
    out += ["", "Tap to shop 👇", f"🛒 {_link(link)}", "",
            f"📌 @{CHANNEL_NAME} · Drip Fashion"]
    return "\n".join(out)


def _t_fit_check(name, cat, orig, deal, discount, link):
    out = [f"💯 <b>Fit check:</b> {name}"]
    if cat:
        out.append(f"<i>#{cat}</i>")
    out.append("")
    out.append("The damage:")
    if discount:
        out.append(f"❌ ₹{orig}")
        out.append(f"✅ <b>₹{deal}</b> (-{discount}%)")
    elif deal:
        out.append(f"💰 <b>₹{deal}</b>")
    out += ["", f"Link 👉 {_link(link)}", "",
            f"📌 @{CHANNEL_NAME} · Drip Fashion"]
    return "\n".join(out)


def _t_deal_alert(name, cat, orig, deal, discount, link):
    out = ["🎯 <b>DEAL ALERT</b> 🎯", "", f"<b>{name}</b>"]
    if cat:
        out.append(f"Category: <i>#{cat}</i>")
    out.append("")
    if discount:
        out.append(f"Original: ₹{orig}")
        out.append(f"Drop price: <b>₹{deal}</b>")
        out.append(f"Discount: <b>{discount}% OFF</b>")
    elif deal:
        out.append(f"Price: <b>₹{deal}</b>")
    out += ["", f"🛒 {_link(link)}", "",
            f"📌 @{CHANNEL_NAME} · Drip Fashion"]
    return "\n".join(out)


TEMPLATES = [
    _t_steal_alert,
    _t_drip_drop,
    _t_loot_loot,
    _t_style_file,
    _t_fit_check,
    _t_deal_alert,
]


def format_caption(row):
    name = html.escape(str(row.get("product_name", "")).strip())
    cat = html.escape(str(row.get("category", "")).strip().replace(" ", ""))
    orig = html.escape(_clean_price(row.get("original_price")))
    deal = html.escape(_clean_price(row.get("deal_price")))
    link = str(row.get("affiliate_link", "")).strip()
    discount = _calc_discount(orig, deal)

    template = random.choice(TEMPLATES)
    return template(name, cat, orig, deal, discount, link)
