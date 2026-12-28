"""
Daily Automated Market, Mutual Fund & Bond Intelligence Builder.
Fetches LIVE data from:
  - Yahoo Finance (NSE Indices, Stocks & ETFs)
  - MFAPI / AMFI (Direct-Growth Mutual Fund NAVs & Multi-Year History)
Generates:
  - data/market_data.json
  - reports/latest_report.md
  - docs/index.html (injecting LIVE data into the Groww-style web app)
  - Optional Telegram push alert (if secrets configured)
"""

from __future__ import annotations

import concurrent.futures
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any

from analyzer import analyze_stock_series, analyze_mutual_fund, enrich_bonds
from config import (
    INDICES,
    STOCKS_AND_ETFS,
    MUTUAL_FUNDS,
    BONDS_CATALOG,
    HORIZON_PLAYBOOK,
    TIMING_RULES,
    TAX_RULES_2026,
    FUTURE_ROADMAP,
)
from notify import send_telegram_alert, send_whatsapp_alert

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
REPORTS_DIR = ROOT / "reports"
DOCS_DIR = ROOT / "docs"
TEMPLATE_PATH = ROOT / "src" / "dashboard_template.html"
LIVE_DASHBOARD_URL = "https://girishchinni95-rgb.github.io/groww-wealth-automation/"

IST = timezone(timedelta(hours=5, minutes=30))
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json,text/plain,*/*",
    "Accept-Language": "en-US,en;q=0.9",
}
_YAHOO_IDX = 0


def nse_market_status(now_ist: datetime) -> dict[str, Any]:
    wd = now_ist.weekday()  # 0=Mon .. 6=Sun
    mins = now_ist.hour * 60 + now_ist.minute
    if wd >= 5:
        return {"state": "CLOSED", "label": "NSE CLOSED (Weekend)", "is_open": False}
    if 9 * 60 <= mins < 9 * 60 + 15:
        return {"state": "PRE_OPEN", "label": "NSE PRE-OPEN", "is_open": False}
    if 9 * 60 + 15 <= mins <= 15 * 60 + 30:
        return {"state": "LIVE", "label": "NSE LIVE MARKET", "is_open": True}
    return {"state": "CLOSED", "label": "NSE CLOSED", "is_open": False}


def http_get_json(url: str, timeout: int = 16, retries: int = 2) -> dict[str, Any] | None:
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            if exc.code == 429 and attempt < retries:
                time.sleep(2.5 * (attempt + 1))
                continue
            if attempt == retries:
                print(f"[warn] GET failed {url}: HTTP {exc.code}", flush=True)
                return None
            time.sleep(1.0 * (attempt + 1))
        except Exception as exc:
            if attempt == retries:
                print(f"[warn] GET failed {url}: {exc}", flush=True)
                return None
            time.sleep(1.0 * (attempt + 1))
    return None


def fetch_yahoo_chart(symbol: str, range_: str = "2y", interval: str = "1d") -> dict[str, Any] | None:
    global _YAHOO_IDX
    host = "query1.finance.yahoo.com" if _YAHOO_IDX % 2 == 0 else "query2.finance.yahoo.com"
    _YAHOO_IDX += 1
    enc = urllib.parse.quote(symbol, safe="")
    url = f"https://{host}/v8/finance/chart/{enc}?interval={interval}&range={range_}"
    return http_get_json(url, timeout=14, retries=2)


def extract_ohlcv_and_meta(payload: dict[str, Any]) -> tuple[list[int], list[float], list[float], list[float], list[float], list[float], dict[str, Any]] | None:
    try:
        res = payload["chart"]["result"][0]
        ts = res.get("timestamp") or []
        q = res["indicators"]["quote"][0]
        meta = res.get("meta") or {}
        return (
            ts,
            q.get("open") or [],
            q.get("high") or [],
            q.get("low") or [],
            q.get("close") or [],
            q.get("volume") or [],
            meta,
        )
    except Exception:
        return None


def _fetch_index(cfg: dict[str, Any]) -> dict[str, Any] | None:
    raw = fetch_yahoo_chart(cfg["symbol"], range_="1y", interval="1d")
    extracted = extract_ohlcv_and_meta(raw) if raw else None
    if not extracted:
        return None
    *ohlcv, meta = extracted
    analyzed = analyze_stock_series(cfg["symbol"], cfg, *ohlcv, live_meta=meta)
    if analyzed:
        print(f"  [idx] {cfg['name']}: {analyzed['price']} ({analyzed['day_chg_pct']:+.2f}%) RSI={analyzed['rsi14']}", flush=True)
    return analyzed


def _fetch_stock(cfg: dict[str, Any]) -> dict[str, Any] | None:
    raw = fetch_yahoo_chart(cfg["symbol"], range_="2y", interval="1d")
    extracted = extract_ohlcv_and_meta(raw) if raw else None
    if not extracted:
        return None
    *ohlcv, meta = extracted
    analyzed = analyze_stock_series(cfg["symbol"], cfg, *ohlcv, live_meta=meta)
    if analyzed:
        print(f"  [eq]  {cfg['symbol']:15s} ₹{analyzed['price']:>9.2f}  {analyzed['signal']:18s} RSI={analyzed['rsi14']} VOL={analyzed['volume']}", flush=True)
    return analyzed


def _fetch_mf(cfg: dict[str, Any]) -> dict[str, Any] | None:
    url = f"https://api.mfapi.in/mf/{cfg['code']}"
    raw = http_get_json(url, timeout=14, retries=1)
    if not raw:
        return None
    analyzed = analyze_mutual_fund(cfg, raw)
    if analyzed:
        print(
            f"  [mf]  {cfg['label']:36s} NAV=₹{analyzed['nav']:<8.2f} "
            f"1Y={analyzed['ret_1y']}% 3Y={analyzed['ret_3y']}%",
            flush=True,
        )
    return analyzed


def _load_prev_cache() -> dict[str, Any]:
    p = DATA_DIR / "market_data.json"
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def build_market_data() -> dict[str, Any]:
    now_ist = datetime.now(IST)
    print(f"[start] Groww-style Wealth Automation run @ {now_ist.strftime('%Y-%m-%d %H:%M IST')}", flush=True)
    prev = _load_prev_cache()
    prev_idx = {x["symbol"]: x for x in prev.get("indices", [])}
    prev_eq = {x["symbol"]: x for x in prev.get("stocks", [])}
    prev_mf = {x["code"]: x for x in prev.get("mutual_funds", [])}

    # AMFI Mutual Funds fetch smoothly in parallel
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        mf_futs = [(cfg, pool.submit(_fetch_mf, cfg)) for cfg in MUTUAL_FUNDS]
        mfs_out = []
        for cfg, fut in mf_futs:
            r = fut.result()
            if r:
                mfs_out.append(r)
            elif cfg["code"] in prev_mf:
                mfs_out.append(prev_mf[cfg["code"]])

    # Yahoo Finance NSE indices & stocks fetch politely sequentially (avoids 429)
    indices_out = []
    for cfg in INDICES:
        r = _fetch_index(cfg)
        if r:
            indices_out.append(r)
        elif cfg["symbol"] in prev_idx:
            indices_out.append(prev_idx[cfg["symbol"]])
        time.sleep(0.35)

    stocks_out = []
    for cfg in STOCKS_AND_ETFS:
        r = _fetch_stock(cfg)
        if r:
            stocks_out.append(r)
        elif cfg["symbol"] in prev_eq:
            stocks_out.append(prev_eq[cfg["symbol"]])
        time.sleep(0.35)

    bonds_out = enrich_bonds(BONDS_CATALOG)

    # Market mood summary from NIFTY 50 + breadth
    nifty = next((i for i in indices_out if i["symbol"] == "^NSEI"), None)
    buy_count = sum(1 for s in stocks_out if "BUY" in s["signal"])
    hold_count = sum(1 for s in stocks_out if "HOLD" in s["signal"])
    exit_count = sum(1 for s in stocks_out if "EXIT" in s["signal"] or "BOOK" in s["signal"])
    if nifty:
        if nifty["rsi14"] < 38:
            mood = "FEAR — Great Accumulation Zone"
        elif nifty["rsi14"] <= 55:
            mood = "NEUTRAL — Ideal Staggered Buying"
        elif nifty["rsi14"] <= 68:
            mood = "BULLISH — Ride Trend, Follow GTT SL"
        else:
            mood = "OVERBOUGHT — Book Partial, Avoid Lump Sum"
    else:
        mood = "NEUTRAL — Staggered SIP Recommended"

    # Sort picks by score descending inside each horizon
    def sort_key(s: dict[str, Any]) -> tuple[int, float]:
        return (s["score"], s["rr_ratio"])

    stocks_sorted = sorted(stocks_out, key=sort_key, reverse=True)

    mkt_status = nse_market_status(now_ist)
    vix = next((i for i in indices_out if i["symbol"] == "^INDIAVIX"), None)

    return {
        "generated_at_ist": now_ist.strftime("%d %b %Y, %I:%M %p IST"),
        "generated_iso": now_ist.isoformat(),
        "market_status": mkt_status,
        "market_mood": mood,
        "india_vix": vix["price"] if vix else None,
        "rbi_repo_rate": 6.00,
        "rbi_repo_note": "Raised +50 bps from 5.50% to 6.00% on 4 Dec 2026",
        "data_sources": {
            "equities": "Live NSE via Yahoo Finance (intraday ticks during 9:15 AM–3:30 PM IST)",
            "mutual_funds": "Official AMFI Direct-Growth NAVs via MFAPI",
            "bonds": "Curated Benchmark Rates (Dec 2026; verify live YTM on RBI Retail Direct / GoldenPi / Groww)",
        },
        "counts": {
            "indices": len(indices_out),
            "stocks_etfs": len(stocks_sorted),
            "mutual_funds": len(mfs_out),
            "bonds": len(bonds_out),
            "buy_signals": buy_count,
            "hold_signals": hold_count,
            "caution_signals": exit_count,
        },
        "indices": indices_out,
        "stocks": stocks_sorted,
        "mutual_funds": mfs_out,
        "bonds": bonds_out,
        "horizon_playbook": HORIZON_PLAYBOOK,
        "timing_rules": TIMING_RULES,
        "tax_rules_2026": TAX_RULES_2026,
        "future_roadmap": FUTURE_ROADMAP,
    }


def render_markdown_report(data: dict[str, Any]) -> str:
    lines = [
        "# Groww-Style Daily Wealth, Signals, Mutual Fund & Bond Report",
        f"**Updated:** {data['generated_at_ist']} | **Market Mood:** {data['market_mood']} | **RBI Repo Rate:** {data['rbi_repo_rate']}%",
        "",
        "> Educational research & automated signal report only — NOT SEBI-registered investment advice.",
        "",
        "## 1. Benchmark Indices",
        "| Index | Price | 1D % | RSI(14) | Support | Resistance | Signal |",
        "| :--- | ---: | ---: | ---: | ---: | ---: | :--- |",
    ]
    for i in data["indices"]:
        lines.append(
            f"| {i['name']} | {i['price']:,.2f} | {i['day_chg_pct']:+.2f}% | {i['rsi14']} | "
            f"{i['support']:,.2f} | {i['resistance']:,.2f} | **{i['signal']}** |"
        )

    for horizon, title in [
        ("short", "2. Short-Term Swing Picks (2 Weeks – 3 Months)"),
        ("medium", "3. Medium-Term Growth Picks (6 – 24 Months)"),
        ("long", "4. Long-Term Wealth Compounders (3 – 10+ Years)"),
    ]:
        picks = [s for s in data["stocks"] if s["horizon"] == horizon]
        lines += [
            "",
            f"## {title}",
            "| Asset | Price | Signal | Entry Zone | Target 1 | Target 2 | Stop-Loss | R:R | RSI |",
            "| :--- | ---: | :--- | :--- | ---: | ---: | ---: | ---: | ---: |",
        ]
        for s in picks:
            lines.append(
                f"| **{s['name']}** (`{s['symbol']}`) | ₹{s['price']:,.2f} | {s['signal']} | "
                f"₹{s['entry_low']:,.0f}–₹{s['entry_high']:,.0f} | ₹{s['target1']:,.0f} ({s['upside_t1_pct']:+.1f}%) | "
                f"₹{s['target2']:,.0f} | ₹{s['stop_loss']:,.0f} ({s['risk_sl_pct']:+.1f}%) | 1:{s['rr_ratio']} | {s['rsi14']} |"
            )

    lines += [
        "",
        "## 5. Top Mutual Funds (Live AMFI Direct-Growth NAVs)",
        "| Fund | Category | Horizon | Tax Type | NAV | 1M % | 6M % | 1Y % | 3Y CAGR | 5Y CAGR |",
        "| :--- | :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for mf in data["mutual_funds"]:
        fmt = lambda v: f"{v:+.2f}%" if v is not None else "—"
        lines.append(
            f"| {mf['name']} | {mf['category']} | {mf['horizon_bucket']} | {mf['tax_type']} | "
            f"₹{mf['nav']:,.2f} | {fmt(mf['ret_1m_abs'])} | {fmt(mf['ret_6m_abs'])} | "
            f"{fmt(mf['ret_1y'])} | {fmt(mf['ret_3y'])} | {fmt(mf['ret_5y'])} |"
        )

    lines += [
        "",
        "## 6. Bonds & Fixed Income (Pre-Tax vs Post-Tax @ 30% Slab)",
        "| Bond / Instrument | Tenure | Safety | Pre-Tax YTM | Post-Tax (0%) | Post-Tax (20%) | Post-Tax (30%) |",
        "| :--- | :--- | :--- | ---: | ---: | ---: | ---: |",
    ]
    for b in data["bonds"]:
        lines.append(
            f"| {b['name']} | {b['tenure_label']} | {b['rating']} | {b['ytm_label']} | "
            f"{b['post_tax_ytm_by_slab']['0']:.2f}% | {b['post_tax_ytm_by_slab']['20']:.2f}% | "
            f"{b['post_tax_ytm_by_slab']['30']:.2f}% |"
        )

    return "\n".join(lines) + "\n"


GROWW_THEME_CSS = """<style id="standalone-theme">
  :root {
    --background: #f6f7f9;
    --content: #f1f3f6;
    --card: #ffffff;
    --border: #e5e7eb;
    --card-border: #e5e7eb;
    --foreground: #12171d;
    --muted-foreground: #5f6b7a;
    --primary: #00b386;
    --primary-foreground: #ffffff;
    --link: #00896b;
    --success: #00a878;
    --warning: #d97706;
    --error: #dc2626;
    --chart-1: #00b386;
    --chart-2: #5367ff;
  }
  @media (prefers-color-scheme: dark) {
    :root {
      --background: #0d1117;
      --content: #161b22;
      --card: #12171f;
      --border: #262e3a;
      --card-border: #262e3a;
      --foreground: #eef2f6;
      --muted-foreground: #94a3b8;
      --primary: #00d09c;
      --primary-foreground: #052e23;
      --link: #00d09c;
      --success: #00d09c;
      --warning: #f59e0b;
      --error: #f87171;
      --chart-1: #00d09c;
      --chart-2: #6b7cff;
    }
  }
  body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, sans-serif; font-size: 14px; margin: 0; }
</style>"""


def inject_html(data: dict[str, Any], out_path: Path) -> None:
    if not TEMPLATE_PATH.exists():
        print(f"[warn] Template not found at {TEMPLATE_PATH}; skipping HTML build.")
        return
    tpl = TEMPLATE_PATH.read_text(encoding="utf-8")
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    rendered = tpl.replace("</head>", GROWW_THEME_CSS + "\n</head>", 1).replace("__MARKET_DATA_JSON__", payload)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(rendered, encoding="utf-8")
    print(f"[ok] Built dashboard -> {out_path} ({len(rendered):,} bytes)")


def _detect_signal_flips(data: dict[str, Any], state_path: Path) -> tuple[list[dict[str, Any]], dict[str, str]]:
    prev_signals: dict[str, str] = {}
    if state_path.exists():
        try:
            prev_signals = json.loads(state_path.read_text(encoding="utf-8")).get("signals", {})
        except Exception:
            prev_signals = {}
    cur_signals = {s["symbol"]: s["signal"] for s in data["stocks"]}
    flips = []
    if prev_signals:
        for s in data["stocks"]:
            old = prev_signals.get(s["symbol"])
            new = s["signal"]
            if old and old != new and ("STRONG BUY" in new or "EXIT" in new or "BOOK" in new or "WAIT / OVERSOLD" in new):
                flips.append({"symbol": s["symbol"], "name": s["name"], "old": old, "new": new, "price": s["price"], "entry_low": s["entry_low"], "entry_high": s["entry_high"], "target1": s["target1"], "stop_loss": s["stop_loss"]})
    return flips, cur_signals


def _is_scheduled_brief_slot(now_ist: datetime) -> str | None:
    mins = now_ist.hour * 60 + now_ist.minute
    if 8 * 60 + 25 <= mins <= 9 * 60 + 10:
        return "PRE-MARKET"
    if 12 * 60 <= mins <= 12 * 60 + 40:
        return "LIVE MID-DAY"
    if 15 * 60 + 35 <= mins <= 16 * 60 + 30:
        return "POST-MARKET CLOSE"
    return None


def build_whatsapp_digest(data: dict[str, Any], flips: list[dict[str, Any]], slot_label: str) -> str:
    nifty = next((i for i in data["indices"] if i["symbol"] == "^NSEI"), None)
    bnk = next((i for i in data["indices"] if i["symbol"] == "^NSEBANK"), None)
    vix = data.get("india_vix")
    lines = [
        f"📈 *LIVE NSE ALERT — {slot_label}*",
        f"🕒 {data['generated_at_ist']} | {data['market_status']['label']}",
    ]
    if nifty:
        lines.append(f"• *NIFTY 50:* {nifty['price']:,.2f} ({nifty['day_chg_pct']:+.2f}%) RSI {nifty['rsi14']}")
    if bnk:
        lines.append(f"• *BANK NIFTY:* {bnk['price']:,.2f} ({bnk['day_chg_pct']:+.2f}%)")
    if vix is not None:
        lines.append(f"• *INDIA VIX:* {vix:.2f} | Mood: {data['market_mood']}")

    if flips:
        lines.append("")
        lines.append("🚨 *LIVE SIGNAL FLIPS:*")
        for f in flips[:6]:
            lines.append(
                f"• *{f['name']}* ₹{f['price']:,.1f}: {f['old']} → *{f['new']}*\n"
                f"  Entry ₹{f['entry_low']:,.0f}–{f['entry_high']:,.0f} | T1 ₹{f['target1']:,.0f} | SL ₹{f['stop_loss']:,.0f}"
            )
    else:
        top_buys = [s for s in data["stocks"] if "STRONG BUY" in s["signal"]][:5]
        lines.append("")
        lines.append("✅ *TOP LIVE BUY SETUPS:*")
        for s in top_buys:
            lines.append(
                f"• *{s['name']}* [{s['horizon'].upper()}] ₹{s['price']:,.1f} ({s['day_chg_pct']:+.2f}%)\n"
                f"  Entry ₹{s['entry_low']:,.0f}–{s['entry_high']:,.0f} | T1 ₹{s['target1']:,.0f} | SL ₹{s['stop_loss']:,.0f}"
            )

    lines.append("")
    lines.append("⏰ Best Entry: 9:30–10:15 AM or 2:45–3:25 PM IST")
    lines.append(f"🔗 Live App: {LIVE_DASHBOARD_URL}")
    return "\n".join(lines)


def build_telegram_digest(data: dict[str, Any], flips: list[dict[str, Any]]) -> str:
    txt = build_whatsapp_digest(data, flips, data["market_status"]["label"])
    return txt.replace("*", "")


def main() -> int:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_DIR.mkdir(parents=True, exist_ok=True)

    now_ist = datetime.now(IST)
    data = build_market_data()

    json_path = DATA_DIR / "market_data.json"
    json_text = json.dumps(data, indent=2, ensure_ascii=False)
    json_path.write_text(json_text, encoding="utf-8")
    # Also publish docs/market_data.json so the live web dashboard can auto-poll every 60s!
    (DOCS_DIR / "market_data.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"[ok] Saved JSON -> {json_path} & docs/market_data.json", flush=True)

    report_md = render_markdown_report(data)
    report_path = REPORTS_DIR / "latest_report.md"
    report_path.write_text(report_md, encoding="utf-8")
    print(f"[ok] Saved Report -> {report_path}", flush=True)

    inject_html(data, DOCS_DIR / "index.html")

    # Smart dedupe alerts: send WhatsApp/Telegram on briefing windows, real signal flips, or FORCE_ALERT=true
    state_path = DATA_DIR / "last_alert_state.json"
    flips, cur_signals = _detect_signal_flips(data, state_path)
    force = os.environ.get("FORCE_ALERT", "false").lower() == "true"
    slot = _is_scheduled_brief_slot(now_ist)
    should_alert = force or bool(flips) or (slot is not None)
    slot_label = slot or ("LIVE FLIP ALERT" if flips else "MANUAL TEST")

    print(f"[alerts] force={force} slot={slot} flips={len(flips)} should_alert={should_alert}", flush=True)

    if should_alert and os.environ.get("SEND_WHATSAPP", "true").lower() == "true":
        wa_msg = build_whatsapp_digest(data, flips, slot_label)
        send_whatsapp_alert(wa_msg)

    if should_alert and os.environ.get("SEND_TELEGRAM", "false").lower() == "true":
        send_telegram_alert(build_telegram_digest(data, flips))

    state_path.write_text(
        json.dumps({"updated_ist": data["generated_at_ist"], "signals": cur_signals}, indent=2),
        encoding="utf-8",
    )

    print(
        f"[done] Status={data['market_status']['label']} Indices={data['counts']['indices']} "
        f"Stocks/ETFs={data['counts']['stocks_etfs']} MFs={data['counts']['mutual_funds']} Bonds={data['counts']['bonds']}",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
