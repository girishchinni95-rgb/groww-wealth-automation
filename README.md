# WealthPilot — Live NSE, Mutual Fund & Bond Automation

A **100% free, zero-server** live Indian market automation running on **GitHub Actions + GitHub Pages + pure Python 3.12**.

- **Live Web App:** https://girishchinni95-rgb.github.io/groww-wealth-automation/
- **Disclaimer:** Educational analytics & real-holding tracker only — **NOT SEBI-registered advice**. Real trades open directly on Groww (`Groww ↗`).

## Live Automation Schedule (Mon–Fri, IST)
- **08:45 AM IST** — Pre-Market Briefing
- **09:45 AM – 03:15 PM IST (every 30 min)** — Live NSE ticks, India VIX, intraday volumes, day high/low & fresh signals
- **04:00 PM IST** — Post-Market Close + Fresh AMFI Mutual Fund NAVs
- **Dashboard Auto-Sync:** The live web app polls `docs/market_data.json` every **60 seconds** automatically!

## Optional Telegram Alerts
If you ever want push alerts on Telegram, add `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` under **Repo Settings → Secrets and variables → Actions**.

## Key Features
- **Live Market**: `NIFTY 50`, `SENSEX`, `BANK NIFTY`, `NIFTY IT`, `INDIA VIX` + top Buy setups.
- **Entry & Exit Signals**: 26 live NSE stocks & ETFs with Day Low/High range, Volume, RSI-14, EMA-20/50/200, Entry Zone, Target 1/2, Stop-Loss, R:R, and direct **Groww ↗** links.
- **Mutual Funds (Tax ON/OFF)**: 20 live AMFI Direct-Growth schemes across 1M–5Y+ with FY 2026-27 slab tax math.
- **Bonds & FD**: Taxable vs Tax-Free PSU bonds, T-Bills, G-Secs, SDLs, RBI FRSB (8.05%), AAA Corporate Bonds, NBFC Bonds, and Tax-Equivalent Yield chart.
- **1M–5Y Plan & SIP Step-Up Calculator**: Complete horizon roadmap & interactive SVG growth curve.
- **My Portfolio**: Track your **Real Groww Holdings** (live P&L, holding days, STCG/LTCG tax estimate, ₹1.25L Tax-Harvest meter, SL/T1 breach alerts) — plus optional Practice Mode toggle.
