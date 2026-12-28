"""
Live WhatsApp & Optional Telegram Notification Sender (100% Free Options).

Supported WhatsApp Providers (configure via GitHub Actions Secrets — NEVER commit secrets!):
  1. CallMeBot Free WhatsApp API (easiest — 60-second setup):
       - WHATSAPP_PHONE      (e.g. +919876543210 or 919876543210)
       - CALLMEBOT_API_KEY   (API key sent to you by CallMeBot on WhatsApp)

  2. Official Meta WhatsApp Cloud API (free tier: 1,000 utility/service conversations/mo):
       - WA_ACCESS_TOKEN     (permanent or temporary system-user bearer token)
       - WA_PHONE_NUMBER_ID  (Meta Business phone number ID)
       - WA_RECIPIENT_PHONE  (digits with country code, e.g. 919876543210)

Optional Telegram Bot fallback:
  - TELEGRAM_BOT_TOKEN
  - TELEGRAM_CHAT_ID
"""

from __future__ import annotations

import json
import os
import re
import urllib.parse
import urllib.request


def _digits_only(phone: str) -> str:
    return re.sub(r"\D+", "", phone or "")


def send_whatsapp_callmebot(message_text: str) -> bool:
    phone = os.environ.get("WHATSAPP_PHONE", "").strip()
    apikey = os.environ.get("CALLMEBOT_API_KEY", "").strip()
    if not phone or not apikey:
        return False

    # CallMeBot works best with compact URL-encoded plain/WhatsApp markdown text
    clean_phone = "+" + _digits_only(phone)
    params = urllib.parse.urlencode(
        {
            "phone": clean_phone,
            "text": message_text[:1800],
            "apikey": apikey,
        }
    )
    url = f"https://api.callmebot.com/whatsapp.php?{params}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            body = resp.read().decode("utf-8", errors="ignore")
            ok = resp.status == 200 and "Message queued" in body or "ERROR" not in body.upper()
            print(f"[whatsapp:callmebot] status={resp.status} ok={ok}", flush=True)
            return ok
    except Exception as exc:
        print(f"[whatsapp:callmebot] failed: {exc}", flush=True)
        return False


def send_whatsapp_meta_cloud(message_text: str) -> bool:
    token = os.environ.get("WA_ACCESS_TOKEN", "").strip()
    phone_id = os.environ.get("WA_PHONE_NUMBER_ID", "").strip()
    recipient = _digits_only(os.environ.get("WA_RECIPIENT_PHONE", "").strip())
    if not token or not phone_id or not recipient:
        return False

    url = f"https://graph.facebook.com/v21.0/{phone_id}/messages"
    payload = json.dumps(
        {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": recipient,
            "type": "text",
            "text": {
                "preview_url": True,
                "body": message_text[:4000],
            },
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            ok = 200 <= resp.status < 300
            print(f"[whatsapp:meta] status={resp.status} ok={ok}", flush=True)
            return ok
    except Exception as exc:
        print(f"[whatsapp:meta] failed: {exc}", flush=True)
        return False


def send_whatsapp_alert(message_text: str) -> bool:
    """Try Official Meta WhatsApp Cloud API first, then CallMeBot."""
    sent = False
    has_meta = all(
        os.environ.get(k, "").strip()
        for k in ("WA_ACCESS_TOKEN", "WA_PHONE_NUMBER_ID", "WA_RECIPIENT_PHONE")
    )
    has_cmb = all(
        os.environ.get(k, "").strip()
        for k in ("WHATSAPP_PHONE", "CALLMEBOT_API_KEY")
    )

    if has_meta:
        sent = send_whatsapp_meta_cloud(message_text) or sent
    if has_cmb:
        sent = send_whatsapp_callmebot(message_text) or sent

    if not has_meta and not has_cmb:
        print(
            "[whatsapp] No WhatsApp secrets configured "
            "(set WHATSAPP_PHONE + CALLMEBOT_API_KEY, or WA_ACCESS_TOKEN + WA_PHONE_NUMBER_ID + WA_RECIPIENT_PHONE). "
            "Skipping WhatsApp push.",
            flush=True,
        )
    return sent


def send_telegram_alert(message_html: str) -> bool:
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        print("[telegram] Telegram secrets not set; skipping push alert.", flush=True)
        return False

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = json.dumps(
        {
            "chat_id": chat_id,
            "text": message_html[:4000],
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            ok = resp.status == 200
            print(f"[telegram] alert sent: {ok}", flush=True)
            return ok
    except Exception as exc:
        print(f"[telegram] alert failed: {exc}", flush=True)
        return False
