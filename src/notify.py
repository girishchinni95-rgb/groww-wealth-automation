"""
Optional Telegram Bot notification sender (100% Free).
Reads TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID from environment / GitHub Secrets.
Skips gracefully if not configured.
"""

from __future__ import annotations

import json
import os
import urllib.request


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
