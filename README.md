# WealthPilot — Live NSE, Mutual Fund, Bond & WhatsApp Automation

A **100% free, zero-server** live Indian market automation running on **GitHub Actions + GitHub Pages + pure Python 3.12**.

- **Live Web App:** https://girishchinni95-rgb.github.io/groww-wealth-automation/
- **Disclaimer:** Educational analytics & real-holding tracker only — **NOT SEBI-registered advice**. Real trades open directly on Groww (`Open on Groww ↗`).

## Live Automation Schedule (Mon–Fri, IST)
- **08:45 AM IST** — Pre-Market Briefing + **WhatsApp Alert**
- **09:15 AM – 03:15 PM IST (every 30 min)** — Live NSE ticks, India VIX, intraday volumes, day high/low + **instant WhatsApp Signal-Flip Alerts** (smart deduplicated via `data/last_alert_state.json`)
- **12:15 PM IST** — Mid-Day Live **WhatsApp Alert**
- **04:00 PM IST** — Post-Market Close + Fresh AMFI Mutual Fund NAVs + **WhatsApp Alert**
- **Dashboard Auto-Sync:** The live web app polls `docs/market_data.json` every **60 seconds** automatically!

## Enable Free WhatsApp Alerts (Choose Either)
Go to **Repo Settings → Secrets and variables → Actions → New repository secret**:

### Option A — CallMeBot (100% Free, 60-Second Setup)
1. Save CallMeBot's official WhatsApp number from `callmebot.com/blog/free-api-whatsapp-messages`.
2. Send: `I allow callmebot to send me messages`
3. Add these 2 GitHub Secrets:
   - `WHATSAPP_PHONE` (e.g. `+91XXXXXXXXXX`)
   - `CALLMEBOT_API_KEY` (key sent on WhatsApp)

### Option B — Official Meta WhatsApp Cloud API (Free 1,000 msgs/mo)
Add these 3 GitHub Secrets:
- `WA_ACCESS_TOKEN`
- `WA_PHONE_NUMBER_ID`
- `WA_RECIPIENT_PHONE` (digits with country code, e.g. `91XXXXXXXXXX`)

### Optional Telegram Fallback
- `TELEGRAM_BOT_TOKEN` & `TELEGRAM_CHAT_ID`

## Test WhatsApp Instantly
Go to **Actions → Live NSE, MF & WhatsApp Wealth Automation → Run workflow** (`send_whatsapp=true`, `force_alert=true`).

## Key Features
- **Live Market**: `NIFTY 50`, `SENSEX`, `BANK NIFTY`, `NIFTY IT`, `INDIA VIX` + top Buy setups.
- **Entry & Exit Signals**: 26 live NSE stocks & ETFs with Day Low/High range, Volume, RSI-14, EMA-20/50/200, Entry Zone, Target 1/2, Stop-Loss, R:R, and direct **Groww ↗** links.
- **Mutual Funds (Tax ON/OFF)**: 20 live AMFI Direct-Growth schemes across 1M–5Y+ with FY 2026-27 slab tax math.
- **Bonds & FD**: Taxable vs Tax-Free PSU bonds, T-Bills, G-Secs, SDLs, RBI FRSB (8.05%), AAA Corporate Bonds, NBFC Bonds, and Tax-Equivalent Yield chart.
- **1M–5Y Plan & SIP Step-Up Calculator**: Complete horizon roadmap & interactive SVG growth curve.
- **My Portfolio**: Track your **Real Groww Holdings** (live P&L, holding days, STCG/LTCG tax estimate, ₹1.25L Tax-Harvest meter, SL/T1 breach alerts) — plus optional Practice Mode toggle.
