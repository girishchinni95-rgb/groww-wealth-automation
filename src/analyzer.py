"""
Technical, Mutual Fund, Bond & FY 2026-27 Indian Tax Analysis Engine.
Calculates RSI(14), EMA(20/50/200), MACD, ATR(14), Support/Resistance,
Short/Medium/Long-term Entry/Exit Zones, MF CAGR, and Pre-Tax vs Post-Tax returns.
"""

from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone
from typing import Any


CESS = 0.04


def ema(values: list[float], period: int) -> list[float]:
    if not values:
        return []
    k = 2.0 / (period + 1)
    out = [values[0]]
    for v in values[1:]:
        out.append(v * k + out[-1] * (1.0 - k))
    return out


def rsi(values: list[float], period: int = 14) -> float | None:
    if len(values) < period + 1:
        return None
    gains = []
    losses = []
    for i in range(1, len(values)):
        delta = values[i] - values[i - 1]
        gains.append(max(delta, 0.0))
        losses.append(max(-delta, 0.0))
    avg_gain = sum(gains[:period]) / period
    avg_loss = sum(losses[:period]) / period
    for i in range(period, len(gains)):
        avg_gain = (avg_gain * (period - 1) + gains[i]) / period
        avg_loss = (avg_loss * (period - 1) + losses[i]) / period
    if avg_loss == 0:
        return 100.0
    rs = avg_gain / avg_loss
    return round(100.0 - (100.0 / (1.0 + rs)), 1)


def atr(highs: list[float], lows: list[float], closes: list[float], period: int = 14) -> float | None:
    if len(closes) < period + 1:
        return None
    trs = []
    for i in range(1, len(closes)):
        tr = max(
            highs[i] - lows[i],
            abs(highs[i] - closes[i - 1]),
            abs(lows[i] - closes[i - 1]),
        )
        trs.append(tr)
    if len(trs) < period:
        return None
    val = sum(trs[:period]) / period
    for tr in trs[period:]:
        val = (val * (period - 1) + tr) / period
    return round(val, 2)


def analyze_stock_series(
    symbol: str,
    meta_cfg: dict[str, Any],
    timestamps: list[int],
    opens: list[float],
    highs: list[float],
    lows: list[float],
    closes: list[float],
    volumes: list[float],
    live_meta: dict[str, Any] | None = None,
) -> dict[str, Any] | None:
    # Filter clean points
    clean = [
        (t, o, h, l, c, v)
        for t, o, h, l, c, v in zip(timestamps, opens, highs, lows, closes, volumes)
        if c is not None and h is not None and l is not None and c > 0
    ]
    if len(clean) < 30:
        return None

    ts = [x[0] for x in clean]
    hs = [float(x[2]) for x in clean]
    ls = [float(x[3]) for x in clean]
    cs = [float(x[4]) for x in clean]
    vs = [float(x[5] or 0) for x in clean]

    live_meta = live_meta or {}
    last = float(live_meta.get("regularMarketPrice") or cs[-1])
    # NOTE: Yahoo's chartPreviousClose is the start of the entire chart range (2y ago), NOT yesterday!
    prev = float(live_meta.get("previousClose") or (cs[-2] if len(cs) >= 2 else last))
    if prev == last and len(cs) >= 2:
        prev = cs[-2]
    day_chg = last - prev
    day_chg_pct = (day_chg / prev * 100.0) if prev else 0.0
    day_high = float(live_meta.get("regularMarketDayHigh") or hs[-1])
    day_low = float(live_meta.get("regularMarketDayLow") or ls[-1])
    day_vol = int(live_meta.get("regularMarketVolume") or vs[-1] or 0)
    mkt_epoch = int(live_meta.get("regularMarketTime") or ts[-1])

    def pct_ago(bars: int) -> float | None:
        if len(cs) > bars and cs[-bars - 1] > 0:
            return round((last / cs[-bars - 1] - 1.0) * 100.0, 2)
        return None

    ema20_arr = ema(cs, 20)
    ema50_arr = ema(cs, 50)
    ema200_arr = ema(cs, 200) if len(cs) >= 200 else ema(cs, min(len(cs), 100))

    e20 = ema20_arr[-1]
    e50 = ema50_arr[-1]
    e200 = ema200_arr[-1]

    macd_fast = ema(cs, 12)
    macd_slow = ema(cs, 26)
    macd_line = [f - s for f, s in zip(macd_fast, macd_slow)]
    macd_sig = ema(macd_line, 9)
    macd_val = macd_line[-1]
    macd_hist = macd_line[-1] - macd_sig[-1]

    rsi14 = rsi(cs, 14) or 50.0
    atr14 = atr(hs, ls, cs, 14) or (last * 0.018)

    high_52w = max(hs[-252:]) if len(hs) >= 252 else max(hs)
    low_52w = min(ls[-252:]) if len(ls) >= 252 else min(ls)
    from_high_pct = round((last / high_52w - 1.0) * 100.0, 2) if high_52w else 0.0

    # Support & Resistance using recent swing windows
    recent_low20 = min(ls[-20:])
    recent_low60 = min(ls[-60:]) if len(ls) >= 60 else min(ls)
    recent_high20 = max(hs[-20:])
    recent_high60 = max(hs[-60:]) if len(hs) >= 60 else max(hs)

    support = round(max(min(e50, recent_low20), recent_low60), 2)
    if support >= last:
        support = round(recent_low20, 2)
    if support >= last:
        support = round(last - 1.5 * atr14, 2)

    resistance = round(max(recent_high20, recent_high60 * 0.99), 2)
    if resistance <= last:
        resistance = round(last + 2.0 * atr14, 2)

    # Trend score (-4 to +5)
    score = 0
    if last > e20:
        score += 1
    else:
        score -= 1
    if last > e50:
        score += 1
    else:
        score -= 1
    if last > e200:
        score += 2
    else:
        score -= 1
    if e20 > e50:
        score += 1
    if macd_hist > 0:
        score += 1
    else:
        score -= 1

    # RSI adjustments
    if rsi14 < 34:
        score += 2  # Oversold bounce setup
    elif 42 <= rsi14 <= 60:
        score += 1  # Healthy entry zone
    elif rsi14 > 74:
        score -= 2  # Overbought — wait for dip / trim

    horizon = meta_cfg.get("horizon", "medium")

    is_cash_etf = symbol == "LIQUIDBEES.NS"

    if is_cash_etf:
        signal = "CASH PARKING"
        entry_low = round(last * 0.999, 2)
        entry_high = round(last * 1.001, 2)
        stop_loss = round(last * 0.995, 2)
        target1 = round(last, 2)
        target2 = round(last, 2)
        entry_time = "Anytime 9:30 AM – 3:25 PM IST via LIMIT order at ₹1,000.00–₹1,000.05"
        exit_time = "Redeem anytime for cash; returns accrue as daily dividend units (~5.5–6.5% p.a. pre-tax)"
        hold_window = "1 day – 6 months (Cash)"
        score = 0
    elif horizon == "short":
        if score >= 4 and rsi14 <= 65:
            signal = "STRONG BUY"
        elif score >= 2 and rsi14 <= 70:
            signal = "BUY / ACCUMULATE"
        elif rsi14 >= 75:
            signal = "BOOK PARTIAL / WAIT"
        elif rsi14 <= 34:
            signal = "WAIT / OVERSOLD"
        elif score <= -2:
            signal = "EXIT / AVOID"
        else:
            signal = "HOLD / WATCH"
        entry_low = round(max(support, last - 0.8 * atr14), 2)
        entry_high = round(last + 0.25 * atr14, 2)
        stop_loss = round(max(0.01, min(entry_low - 1.2 * atr14, last - 2.0 * atr14)), 2)
        target1 = round(max(resistance, last + 2.5 * atr14), 2)
        target2 = round(max(target1 * 1.045, last + 4.2 * atr14), 2)
        entry_time = "9:30–10:15 AM IST (after opening volatility settles) or 3:10–3:25 PM IST on support close"
        exit_time = "3:00–3:25 PM IST at Target 1/2, or auto GTT Stop-Loss (never hold past -5% to -7%)"
        hold_window = "2 weeks – 3 months (Swing)"
    elif horizon == "medium":
        if score >= 4 and rsi14 <= 65:
            signal = "STRONG BUY"
        elif score >= 2 and rsi14 <= 70:
            signal = "BUY / ACCUMULATE"
        elif rsi14 >= 75:
            signal = "BOOK PARTIAL / WAIT"
        elif rsi14 <= 34:
            signal = "WAIT / OVERSOLD"
        elif score <= -2:
            signal = "EXIT / AVOID"
        else:
            signal = "HOLD / WATCH"
        entry_low = round(max(min(e50, last - 1.8 * atr14), low_52w), 2)
        entry_high = round(last + 0.4 * atr14, 2)
        stop_loss = round(max(0.01, min(e200 * 0.96, last - 4.0 * atr14)), 2)
        target1 = round(max(high_52w * 1.05, last * 1.15), 2)
        target2 = round(max(target1 * 1.10, high_52w * 1.18, last * 1.28), 2)
        entry_time = "Staggered in 3 tranches: buy 1/3 now, 1/3 near 50-EMA, 1/3 near 200-EMA (2:45–3:20 PM IST)"
        exit_time = "Review quarterly results; trim 40% at Target 1, trail stop-loss to entry for Target 2"
        hold_window = "6 – 24 months"
    else:
        if score >= 4 and rsi14 <= 65:
            signal = "STRONG BUY"
        elif score >= 2 and rsi14 <= 70:
            signal = "BUY / ACCUMULATE"
        elif rsi14 >= 75:
            signal = "BOOK PARTIAL / WAIT"
        elif rsi14 <= 36:
            signal = "WAIT / OVERSOLD"
        elif score <= -2:
            signal = "EXIT / AVOID"
        else:
            signal = "HOLD / WATCH"
        entry_low = round(min(e50, last * 0.95), 2)
        entry_high = round(last * 1.01, 2)
        stop_loss = round(max(0.01, e200 * 0.88), 2)
        target1 = round(last * 1.38, 2)
        target2 = round(last * 1.75, 2)
        entry_time = "Monthly SIP on 5th/15th (or add extra lump sum whenever NIFTY drops >5% / RSI < 38)"
        exit_time = "Hold 3–10+ yrs for 12.5% LTCG (>₹1.25L/yr exempt); harvest ₹1.25L profit every March 25–30"
        hold_window = "3 – 10+ years"

    if is_cash_etf:
        rr_ratio = 1.0
    else:
        risk = max(last - stop_loss, 0.01)
        reward1 = max(target1 - last, 0.0)
        rr_ratio = round(reward1 / risk, 2)

    # Sparkline (last 60 closes)
    spark = [round(x, 2) for x in cs[-60:]]
    ist_tz = timezone(timedelta(hours=5, minutes=30))
    last_date = datetime.fromtimestamp(mkt_epoch, tz=ist_tz).strftime("%Y-%m-%d")
    market_time_ist = datetime.fromtimestamp(mkt_epoch, tz=ist_tz).strftime("%d %b, %I:%M %p IST")
    clean_sym = symbol.replace(".NS", "").replace(".BO", "").replace("^", "")
    groww_url = (
        f"https://groww.in/stocks/{clean_sym.lower()}"
        if meta_cfg.get("asset_type") == "Stock"
        else f"https://groww.in/search?q={meta_cfg['name'].replace(' ', '%20')}"
    )

    return {
        "symbol": symbol,
        "name": meta_cfg["name"],
        "sector": meta_cfg.get("sector", "Broad Market"),
        "asset_type": meta_cfg.get("asset_type", "Stock"),
        "horizon": horizon,
        "risk_level": meta_cfg.get("risk", "Moderate"),
        "why_buy": meta_cfg.get("why", ""),
        "price": round(last, 2),
        "prev_close": round(prev, 2),
        "day_high": round(day_high, 2),
        "day_low": round(day_low, 2),
        "volume": day_vol,
        "market_time_ist": market_time_ist,
        "groww_url": groww_url,
        "day_chg": round(day_chg, 2),
        "day_chg_pct": round(day_chg_pct, 2),
        "ret_1m": pct_ago(21),
        "ret_3m": pct_ago(63),
        "ret_6m": pct_ago(126),
        "ret_1y": pct_ago(252),
        "ema20": round(e20, 2),
        "ema50": round(e50, 2),
        "ema200": round(e200, 2),
        "rsi14": rsi14,
        "macd": round(macd_val, 2),
        "macd_hist": round(macd_hist, 2),
        "atr14": atr14,
        "high_52w": round(high_52w, 2),
        "low_52w": round(low_52w, 2),
        "from_high_pct": from_high_pct,
        "support": support,
        "resistance": resistance,
        "score": score,
        "signal": signal,
        "entry_low": entry_low,
        "entry_high": entry_high,
        "target1": target1,
        "target2": target2,
        "stop_loss": stop_loss,
        "upside_t1_pct": round((target1 / last - 1.0) * 100.0, 2),
        "upside_t2_pct": round((target2 / last - 1.0) * 100.0, 2),
        "risk_sl_pct": round((stop_loss / last - 1.0) * 100.0, 2),
        "rr_ratio": rr_ratio,
        "entry_time": entry_time,
        "exit_time": exit_time,
        "hold_window": hold_window,
        "last_date": last_date,
        "spark": spark,
    }


def _parse_amfi_date(s: str) -> datetime:
    return datetime.strptime(s, "%d-%m-%Y")


def analyze_mutual_fund(cfg: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any] | None:
    rows = payload.get("data") or []
    meta = payload.get("meta") or {}
    if not rows:
        return None

    parsed = []
    for r in rows[:2200]:
        try:
            d = _parse_amfi_date(r["date"])
            nav = float(r["nav"])
            if nav > 0:
                parsed.append((d, nav))
        except Exception:
            continue
    if not parsed:
        return None

    parsed.sort(key=lambda x: x[0], reverse=True)
    latest_dt, latest_nav = parsed[0]

    def nav_on_or_before(days_back: int) -> tuple[datetime, float] | None:
        target = latest_dt - timedelta(days=days_back)
        for d, nav in parsed:
            if d <= target:
                return d, nav
        return None

    def abs_return(days_back: int) -> float | None:
        ref = nav_on_or_before(days_back)
        if not ref:
            return None
        return round((latest_nav / ref[1] - 1.0) * 100.0, 2)

    def annualized_return(days_back: int) -> float | None:
        ref = nav_on_or_before(days_back)
        if not ref:
            return None
        actual_days = (latest_dt - ref[0]).days
        if actual_days < 20:
            return None
        yrs = actual_days / 365.25
        if yrs < 0.9:
            return round((latest_nav / ref[1] - 1.0) * (365.25 / actual_days) * 100.0, 2)
        return round(((latest_nav / ref[1]) ** (1.0 / yrs) - 1.0) * 100.0, 2)

    r_1m_abs = abs_return(30)
    r_3m_abs = abs_return(91)
    r_6m_abs = abs_return(182)
    r_1m_ann = annualized_return(30)
    r_3m_ann = annualized_return(91)
    r_6m_ann = annualized_return(182)
    r_1y = annualized_return(365)
    r_3y = annualized_return(365 * 3)
    r_5y = annualized_return(365 * 5)

    # Sparkline (sampled ~36 points over past 1 year) + full dated chart series
    one_yr = [p for p in parsed if (latest_dt - p[0]).days <= 370]
    one_yr.reverse()
    step = max(1, len(one_yr) // 36)
    spark = [round(p[1], 4) for p in one_yr[::step]]
    step_1y = max(1, len(one_yr) // 60)
    hist_1y = [[int(p[0].timestamp()), round(p[1], 3)] for p in one_yr[::step_1y]]

    three_yr = [p for p in parsed if (latest_dt - p[0]).days <= 1100]
    three_yr.reverse()
    step_3y = max(1, len(three_yr) // 72)
    hist_3y = [[int(p[0].timestamp()), round(p[1], 3)] for p in three_yr[::step_3y]]

    return {
        "code": cfg["code"],
        "name": cfg.get("label") or meta.get("scheme_name", ""),
        "amfi_name": meta.get("scheme_name", ""),
        "fund_house": meta.get("fund_house", ""),
        "category": cfg["category"],
        "amfi_category": meta.get("scheme_category", ""),
        "tax_type": cfg["tax_type"],  # "equity", "debt", "gold_mf"
        "ideal_horizon": cfg["ideal_horizon"],
        "horizon_bucket": cfg["horizon_bucket"],  # "1M-3M", "3M-1Y", "1Y-3Y", "3Y-5Y+"
        "risk": cfg["risk"],
        "exit_load": cfg["exit_load"],
        "min_sip": cfg.get("min_sip", 500),
        "expense_est": cfg.get("expense_est", 0.35),
        "why": cfg["why"],
        "nav": round(latest_nav, 4),
        "nav_date": latest_dt.strftime("%Y-%m-%d"),
        "ret_1m_abs": r_1m_abs,
        "ret_3m_abs": r_3m_abs,
        "ret_6m_abs": r_6m_abs,
        "ret_1m_ann": r_1m_ann,
        "ret_3m_ann": r_3m_ann,
        "ret_6m_ann": r_6m_ann,
        "ret_1y": r_1y,
        "ret_3y": r_3y,
        "ret_5y": r_5y,
        "spark": spark,
        "hist_1y": hist_1y,
        "hist_3y": hist_3y,
        "groww_url": f"https://groww.in/mutual-funds/search?q={cfg.get('label', '').replace(' (Direct)', '').replace(' ', '%20')}",
    }


def effective_tax_rate(slab: float, tax_type: str, holding_months: int, gain_inr: float = 100000.0) -> float:
    """
    FY 2026-27 (Income Tax Act, 2025) effective tax rate on capital gains/interest.
    slab: marginal slab e.g. 0.0, 0.05, 0.10, 0.15, 0.20, 0.30 (before 4% cess)
    """
    if tax_type == "tax_free_coupon":
        return 0.0
    if tax_type == "equity":
        if holding_months <= 12:
            return 0.20 * (1.0 + CESS)
        taxable = max(0.0, gain_inr - 125000.0)
        if gain_inr <= 0:
            return 0.0
        return (taxable * 0.125 * (1.0 + CESS)) / gain_inr
    if tax_type == "gold_etf":
        if holding_months <= 12:
            return slab * (1.0 + CESS)
        return 0.125 * (1.0 + CESS)
    if tax_type == "gold_mf":
        if holding_months <= 24:
            return slab * (1.0 + CESS)
        return 0.125 * (1.0 + CESS)
    # debt / fd / taxable bond coupon
    return slab * (1.0 + CESS)


def enrich_bonds(bonds: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out = []
    for b in bonds:
        ytm = b["ytm_mid"]
        tax_type = b["tax_type"]
        post_tax = {}
        tax_equiv = {}
        for slab in (0, 5, 10, 15, 20, 30):
            s = slab / 100.0
            eff = effective_tax_rate(s, tax_type, b.get("tenure_months", 36))
            pt = round(ytm * (1.0 - eff), 2)
            post_tax[str(slab)] = pt
            if tax_type == "tax_free_coupon" and slab > 0:
                tax_equiv[str(slab)] = round(ytm / (1.0 - s * (1.0 + CESS)), 2)
            else:
                tax_equiv[str(slab)] = round(ytm, 2)
        item = dict(b)
        item["post_tax_ytm_by_slab"] = post_tax
        item["tax_equiv_ytm_by_slab"] = tax_equiv
        out.append(item)
    return out
