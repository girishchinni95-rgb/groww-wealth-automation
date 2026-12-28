# Groww-Style Automated Wealth, Mutual Fund & Bond Planner (India)

A **100% free, zero-server** daily market automation powered by **GitHub Actions + GitHub Pages + pure Python 3.12**.

> **Disclaimer:** Educational analytics, paper trading, and automated signal generation only — **NOT SEBI-registered investment advice**. It does **not** automatically place real-money orders on Groww.

## What It Automates (Mon–Fri, IST)
- **08:45 AM IST** — Pre-Market Briefing: NSE Indices, fresh BUY/HOLD/EXIT signals, exact **Entry Zone, Target 1/2, Stop-Loss, Risk:Reward**, and best IST entry/exit windows.
- **04:00 PM IST** — Post-Market Recap: Updated closes, **AMFI Direct-Growth Mutual Fund NAVs** (1M, 3M, 6M, 1Y, 3Y, 5Y CAGR), and **Bond & Fixed-Income yields**.
- **Optional Free Telegram Alerts**: Add `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` in **Settings → Secrets → Actions** to receive instant mobile briefings twice daily.

## Live Data Sources (100% Free, No API Key Needed)
1. **Yahoo Finance (`query1.finance.yahoo.com`)** — NSE Indices (`^NSEI`, `^BSESN`, `^NSEBANK`), Short/Medium/Long-term stocks, and ETFs (`NIFTYBEES.NS`, `GOLDBEES.NS`, `LIQUIDBEES.NS`, etc.)
2. **MFAPI (`api.mfapi.in`)** — Live official AMFI Direct-Growth Mutual Fund NAVs & multi-year history.
3. **Curated Bonds & FY 2026-27 Tax Engine** — T-Bills, G-Secs, SDLs, RBI FRSB 2020 (8.05%), AAA Corporate Bonds, High-Yield NBFC Bonds, Secondary-Market Tax-Free PSU Bonds (Section 10(15)), 54EC / Section 85 CGTE Capital Gain Bonds, and Bank FDs with pre-tax vs post-tax comparisons across slabs (0%, 5%, 10%, 15%, 20%, 30% + 4% cess).

## Interactive Groww-Style Dashboard (`docs/index.html`)
1. **Explore**: Benchmark indices, market mood, top short/medium/long picks.
2. **Entry & Exit Signals**: Live RSI-14, EMA-20/50/200, Support/Resistance, exact Entry/Target/SL, IST timing windows.
3. **Mutual Funds (Tax ON/OFF)**: Toggle your tax slab and horizon (`1M` to `5Y+`) to see exact **pre-tax vs post-tax** net returns.
4. **Bonds & Fixed Income**: Taxable vs Tax-Free bonds + **Tax-Equivalent Yield** calculator.
5. **Wealth Planner & Calculators**: SIP, Step-Up SIP, Lump-Sum, Goal Planner, and 1M–5Y Tax-Smart Allocation Playbook.
6. **Watchlist & Paper Trading**: Groww-style virtual Buy/Sell order ticket + live P&L tracker saved in `localStorage`.

## Run Locally
```bash
python3 src/fetch_and_build.py
```
Outputs:
- `data/market_data.json`
- `reports/latest_report.md`
- `docs/index.html` (enable **GitHub Pages → Deploy from branch `main` / `/docs`** for a live mobile-friendly web app!)
