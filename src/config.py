"""
Curated Indian Universe: NSE Indices, Short/Medium/Long Stocks & ETFs,
Verified Live AMFI Direct-Growth Mutual Funds, Bonds (Taxable & Tax-Free),
1M-5Y Playbook, IST Timing Rules, FY 2026-27 Tax Rules & Future Roadmap.
"""

INDICES = [
    {"symbol": "^NSEI", "name": "NIFTY 50", "asset_type": "Index", "horizon": "long", "sector": "Large Cap Benchmark"},
    {"symbol": "^BSESN", "name": "SENSEX", "asset_type": "Index", "horizon": "long", "sector": "30 Blue-Chips"},
    {"symbol": "^NSEBANK", "name": "BANK NIFTY", "asset_type": "Index", "horizon": "medium", "sector": "Banking & Finance"},
    {"symbol": "^CNXIT", "name": "NIFTY IT", "asset_type": "Index", "horizon": "medium", "sector": "IT Services"},
]

STOCKS_AND_ETFS = [
    # --- SHORT-TERM SWING / TACTICAL (2 Weeks – 3 Months) ---
    {"symbol": "RELIANCE.NS", "name": "Reliance Industries", "sector": "Energy / Telecom / Retail", "asset_type": "Stock", "horizon": "short", "risk": "Moderate", "why": "Heavyweight index leader; ideal for 20/50-EMA swing rebounds with tight liquidity."},
    {"symbol": "ICICIBANK.NS", "name": "ICICI Bank", "sector": "Private Banking", "asset_type": "Stock", "horizon": "short", "risk": "Moderate", "why": "Strong earnings momentum and cleanest asset quality among large Indian banks."},
    {"symbol": "SBIN.NS", "name": "State Bank of India", "sector": "PSU Banking", "asset_type": "Stock", "horizon": "short", "risk": "Moderate-High", "why": "High-beta banking swing leader responding fast to RBI policy & credit growth."},
    {"symbol": "INFY.NS", "name": "Infosys", "sector": "IT Services", "asset_type": "Stock", "horizon": "short", "risk": "Moderate", "why": "Range-bound institutional favorite; clean support/resistance swing setups."},
    {"symbol": "LT.NS", "name": "Larsen & Toubro", "sector": "Infra & Capex", "asset_type": "Stock", "horizon": "short", "risk": "Moderate", "why": "India capex proxy with strong order book momentum."},
    {"symbol": "TATASTEEL.NS", "name": "Tata Steel", "sector": "Metals", "asset_type": "Stock", "horizon": "short", "risk": "High", "why": "Cyclical swing play; strictly follow ATR stop-loss and book quickly at resistance."},
    {"symbol": "SUNPHARMA.NS", "name": "Sun Pharma", "sector": "Pharma", "asset_type": "Stock", "horizon": "short", "risk": "Moderate", "why": "Defensive momentum leader during broader market pullbacks."},

    # --- MEDIUM-TERM GROWTH (6 – 24 Months) ---
    {"symbol": "HDFCBANK.NS", "name": "HDFC Bank", "sector": "Private Banking", "asset_type": "Stock", "horizon": "medium", "risk": "Low-Moderate", "why": "India's largest private bank; steady re-rating & deposit-led compounding over 1–2 yrs."},
    {"symbol": "BHARTIARTL.NS", "name": "Bharti Airtel", "sector": "Telecom", "asset_type": "Stock", "horizon": "medium", "risk": "Moderate", "why": "ARPU expansion + 5G capex moderation driving strong free cash flows."},
    {"symbol": "M&M.NS", "name": "Mahindra & Mahindra", "sector": "Auto & SUVs", "asset_type": "Stock", "horizon": "medium", "risk": "Moderate", "why": "SUV & EV leadership plus resilient rural tractor demand."},
    {"symbol": "TCS.NS", "name": "Tata Consultancy Services", "sector": "IT Services", "asset_type": "Stock", "horizon": "medium", "risk": "Low-Moderate", "why": "High-ROE global IT bellwether with steady dividends and buybacks."},
    {"symbol": "NTPC.NS", "name": "NTPC", "sector": "Power & Renewables", "asset_type": "Stock", "horizon": "medium", "risk": "Moderate", "why": "Regulated returns + massive solar/renewable capacity expansion."},
    {"symbol": "ITC.NS", "name": "ITC Ltd", "sector": "FMCG / Diversified", "asset_type": "Stock", "horizon": "medium", "risk": "Low-Moderate", "why": "Strong dividend yield (~3%+) cushioning downside during volatile quarters."},
    {"symbol": "GOLDBEES.NS", "name": "Nippon Gold BeES ETF", "sector": "Gold Commodity", "asset_type": "ETF", "horizon": "medium", "risk": "Moderate", "why": "Currency & inflation hedge; qualifies for 12.5% LTCG after just 12 months (listed ETF)."},

    # --- LONG-TERM WEALTH COMPOUNDERS (3 – 10+ Years) ---
    {"symbol": "NIFTYBEES.NS", "name": "Nippon Nifty 50 BeES", "sector": "Broad India Index", "asset_type": "ETF", "horizon": "long", "risk": "Moderate", "why": "Lowest-friction core portfolio building block tracking India's top 50 companies."},
    {"symbol": "JUNIORBEES.NS", "name": "Nippon Nifty Next 50 BeES", "sector": "Future Large Caps", "asset_type": "ETF", "horizon": "long", "risk": "Moderate-High", "why": "Next 50 emerging blue-chips with historically higher growth than Nifty 50 over 5Y+."},
    {"symbol": "MID150BEES.NS", "name": "Nippon Midcap 150 BeES", "sector": "Mid Cap Index", "asset_type": "ETF", "horizon": "long", "risk": "High", "why": "Broadly diversified 150 mid-cap leaders for 5Y–10Y wealth acceleration."},
    {"symbol": "BAJFINANCE.NS", "name": "Bajaj Finance", "sector": "NBFC Lending", "asset_type": "Stock", "horizon": "long", "risk": "Moderate-High", "why": "Premier consumer lending franchise built for multi-year digital credit growth."},
    {"symbol": "TITAN.NS", "name": "Titan Company", "sector": "Consumer / Jewellery", "asset_type": "Stock", "horizon": "long", "risk": "Moderate", "why": "Organised jewellery shift (Tanishq) + rising Indian middle-class income."},
    {"symbol": "ASIANPAINT.NS", "name": "Asian Paints", "sector": "Consumer / Paints", "asset_type": "Stock", "horizon": "long", "risk": "Moderate", "why": "Deep distribution moat & recovery compounder for patient 5Y+ investors."},
    {"symbol": "LIQUIDBEES.NS", "name": "Nippon Liquid BeES ETF", "sector": "Cash / Overnight", "asset_type": "ETF", "horizon": "long", "risk": "Very Low", "why": "Instant-pledge cash parking inside your demat account between trades."},
]

MUTUAL_FUNDS = [
    # 1M - 3M SAFE PARKING
    {"code": 119833, "label": "SBI Overnight Fund (Direct)", "category": "Overnight Debt", "tax_type": "debt", "ideal_horizon": "1 Day – 1 Month", "horizon_bucket": "1M-3M", "risk": "Very Low", "exit_load": "Nil", "expense_est": 0.10, "why": "Safest debt fund; zero credit/duration risk. Ideal for short parking before deploying."},
    {"code": 143269, "label": "Parag Parikh Liquid Fund (Direct)", "category": "Liquid Debt", "tax_type": "debt", "ideal_horizon": "1 – 3 Months", "horizon_bucket": "1M-3M", "risk": "Low", "exit_load": "Graded ≤7 days, Nil after", "expense_est": 0.15, "why": "Conservative sovereign/T-bill tilted liquid fund for emergency cash."},
    {"code": 119091, "label": "HDFC Liquid Fund (Direct)", "category": "Liquid Debt", "tax_type": "debt", "ideal_horizon": "1 – 3 Months", "horizon_bucket": "1M-3M", "risk": "Low", "exit_load": "Graded ≤7 days, Nil after", "expense_est": 0.20, "why": "Massive AUM, high liquidity, T+1/insta redemption option."},

    # 3M - 1Y SHORT TERM & TAX-SMART
    {"code": 119092, "label": "HDFC Money Market Fund (Direct)", "category": "Money Market Debt", "tax_type": "debt", "ideal_horizon": "3 – 12 Months", "horizon_bucket": "3M-1Y", "risk": "Low", "exit_load": "Nil", "expense_est": 0.22, "why": "Strong choice for 0%–10% tax slabs; higher yield than liquid with <1Y maturity."},
    {"code": 120398, "label": "ICICI Pru Ultra Short Term (Direct)", "category": "Ultra Short Debt", "tax_type": "debt", "ideal_horizon": "3 – 9 Months", "horizon_bucket": "3M-1Y", "risk": "Low-Moderate", "exit_load": "Nil", "expense_est": 0.38, "why": "Slightly higher accrual than liquid funds for 6M–12M goals."},
    {"code": 120401, "label": "Invesco India Arbitrage Fund (Direct)", "category": "Arbitrage Hybrid", "tax_type": "equity", "ideal_horizon": "3 – 18 Months", "horizon_bucket": "3M-1Y", "risk": "Low", "exit_load": "0.5% ≤15 days, Nil after", "expense_est": 0.40, "why": "KING for 20%–30% tax slabs! Near-liquid risk with EQUITY taxation (₹1.25L/yr LTCG 0% tax >12M)."},

    # 1Y - 3Y MEDIUM TERM
    {"code": 131373, "label": "Kotak Equity Savings Fund (Direct)", "category": "Equity Savings Hybrid", "tax_type": "equity", "ideal_horizon": "1 – 3 Years", "horizon_bucket": "1Y-3Y", "risk": "Moderate", "exit_load": "1% ≤90 days (above 8% units)", "expense_est": 0.55, "why": "Mix of ~25–30% equity + arbitrage + debt. Low volatility + full equity tax benefit!"},
    {"code": 118987, "label": "HDFC Corporate Bond Fund (Direct)", "category": "Corporate Bond Debt", "tax_type": "debt", "ideal_horizon": "2 – 3+ Years", "horizon_bucket": "1Y-3Y", "risk": "Low-Moderate", "exit_load": "Nil", "expense_est": 0.35, "why": "AAA-heavy corporate debt; great accrual for 0%–10% tax slabs (tax deferred until redemption)."},
    {"code": 120608, "label": "ICICI Pru Short Term Gilt (Direct)", "category": "Short Term Gilt", "tax_type": "debt", "ideal_horizon": "1.5 – 3 Years", "horizon_bucket": "1Y-3Y", "risk": "Low-Moderate", "exit_load": "Nil", "expense_est": 0.45, "why": "Government securities with zero default risk."},
    {"code": 119707, "label": "SBI Gilt Fund (Direct)", "category": "Long Gilt Debt", "tax_type": "debt", "ideal_horizon": "3 – 5 Years", "horizon_bucket": "1Y-3Y", "risk": "Moderate", "exit_load": "Nil", "expense_est": 0.46, "why": "Pure sovereign G-Sec fund; benefits sharply when RBI eventually cuts interest rates."},
    {"code": 119788, "label": "SBI Gold Fund (Direct)", "category": "Gold FoF", "tax_type": "gold_mf", "ideal_horizon": "2 – 5 Years", "horizon_bucket": "1Y-3Y", "risk": "Moderate-High", "exit_load": "1% ≤15 days", "expense_est": 0.10, "why": "Rupee/inflation hedge (note: Gold MF LTCG kicks in at >24M; Gold ETF at >12M)."},

    # 3Y - 5Y+ LONG TERM WEALTH
    {"code": 118968, "label": "HDFC Balanced Advantage (Direct)", "category": "Dynamic Asset Alloc", "tax_type": "equity", "ideal_horizon": "3 – 5+ Years", "horizon_bucket": "3Y-5Y+", "risk": "Moderate-High", "exit_load": "1% ≤1 yr (15% free)", "expense_est": 0.78, "why": "Auto-rebalances equity & debt based on market valuations; smoother wealth creation."},
    {"code": 120716, "label": "UTI Nifty 50 Index Fund (Direct)", "category": "Index Large Cap", "tax_type": "equity", "ideal_horizon": "5+ Years", "horizon_bucket": "3Y-5Y+", "risk": "High", "exit_load": "Nil", "expense_est": 0.18, "why": "Ultra-low cost core index fund with zero exit load & zero fund-manager risk."},
    {"code": 143341, "label": "UTI Nifty Next 50 Index (Direct)", "category": "Index Next 50", "tax_type": "equity", "ideal_horizon": "5 – 7+ Years", "horizon_bucket": "3Y-5Y+", "risk": "Very High", "exit_load": "Nil", "expense_est": 0.34, "why": "Strong satellite growth booster alongside Nifty 50."},
    {"code": 118632, "label": "Nippon India Large Cap (Direct)", "category": "Active Large Cap", "tax_type": "equity", "ideal_horizon": "4 – 7+ Years", "horizon_bucket": "3Y-5Y+", "risk": "High", "exit_load": "1% ≤7 days", "expense_est": 0.75, "why": "Consistent alpha generator among actively managed large-cap funds."},
    {"code": 122639, "label": "Parag Parikh Flexi Cap (Direct)", "category": "Flexi Cap Equity", "tax_type": "equity", "ideal_horizon": "5 – 10+ Years", "horizon_bucket": "3Y-5Y+", "risk": "High", "exit_load": "2% ≤1Y, 1% ≤2Y", "expense_est": 0.62, "why": "India's flagship value-oriented flexi-cap with strong downside protection."},
    {"code": 118955, "label": "HDFC Flexi Cap Fund (Direct)", "category": "Flexi Cap Equity", "tax_type": "equity", "ideal_horizon": "5 – 10+ Years", "horizon_bucket": "3Y-5Y+", "risk": "High", "exit_load": "1% ≤1 yr", "expense_est": 0.74, "why": "Proven large-AUM flexi-cap performer across market cycles."},
    {"code": 147622, "label": "Motilal Oswal Midcap 150 Index (Direct)", "category": "Mid Cap Index", "tax_type": "equity", "ideal_horizon": "5 – 10+ Years", "horizon_bucket": "3Y-5Y+", "risk": "Very High", "exit_load": "Nil", "expense_est": 0.27, "why": "Pure mid-cap wealth engine at a fraction of active-fund fees."},
    {"code": 118778, "label": "Nippon India Small Cap (Direct)", "category": "Small Cap Equity", "tax_type": "equity", "ideal_horizon": "7 – 10+ Years", "horizon_bucket": "3Y-5Y+", "risk": "Very High", "exit_load": "1% ≤1 yr", "expense_est": 0.68, "why": "Long-term small-cap compounder; SIP only, never short-term lump sum!"},
    {"code": 147481, "label": "Parag Parikh ELSS Tax Saver (Direct)", "category": "ELSS (3Y Lock-in)", "tax_type": "equity", "ideal_horizon": "3 – 10+ Years", "horizon_bucket": "3Y-5Y+", "risk": "High", "exit_load": "3Y Lock-in", "expense_est": 0.62, "why": "Tax deduction under Old Regime (80C) + disciplined flexi-cap style returns."},
]

BONDS_CATALOG = [
    {
        "name": "RBI Floating Rate Savings Bond (FRSB 2020)",
        "category": "Sovereign Floating Bond",
        "tenure_label": "7 Years (lock-in; sr. exit earlier)",
        "tenure_months": 84,
        "rating": "Sovereign (Zero Default)",
        "ytm_mid": 8.05,
        "ytm_label": "8.05% p.a.",
        "tax_type": "debt",
        "where_to_buy": "RBI Retail Direct / SBI / HDFC / ICICI / Axis / StockHolding",
        "note": "Linked to NSC + 0.35%, resets every 6 months. Best risk-free pre-tax yield in India for 0%–20% slabs (interest taxable at slab).",
    },
    {
        "name": "AAA Corporate / PSU Bonds (e.g., HDFC, REC, PFC, NABARD)",
        "category": "Investment-Grade Corporate Bond",
        "tenure_label": "2 – 5 Years",
        "tenure_months": 36,
        "rating": "AAA (Very Safe)",
        "ytm_mid": 7.90,
        "ytm_label": "7.50% – 8.30%",
        "tax_type": "debt",
        "where_to_buy": "Groww Bonds / GoldenPi / IndiaBonds / Wint Wealth",
        "note": "Beats bank FDs by ~0.7%–1.2% with top AAA safety. Check liquidity & hold to maturity.",
    },
    {
        "name": "Senior Secured NBFC Bonds (A / AA Rated)",
        "category": "High-Yield Corporate Bond",
        "tenure_label": "1.5 – 3 Years",
        "tenure_months": 24,
        "rating": "A to AA (Moderate Risk)",
        "ytm_mid": 10.25,
        "ytm_label": "9.50% – 11.50%",
        "tax_type": "debt",
        "where_to_buy": "Wint Wealth / GoldenPi / IndiaBonds",
        "note": "Higher yield; cap allocation at ≤15% of debt portfolio and diversify across 4–5 issuers (avoid BBB- unless high risk tolerance).",
    },
    {
        "name": "State Development Loans (SDLs)",
        "category": "State Govt Sovereign Bond",
        "tenure_label": "3 – 10 Years",
        "tenure_months": 60,
        "rating": "Sovereign-Backed",
        "ytm_mid": 7.45,
        "ytm_label": "7.30% – 7.60%",
        "tax_type": "debt",
        "where_to_buy": "RBI Retail Direct / NSE goBID",
        "note": "Pays ~0.7%–0.8% more than Central G-Secs with virtually identical sovereign backing.",
    },
    {
        "name": "Tax-Free PSU Bonds (NHAI / IRFC / PFC / REC — Sec 10(15))",
        "category": "Tax-Free Bond (Secondary Mkt)",
        "tenure_label": "2 – 8 Years remaining",
        "tenure_months": 60,
        "rating": "AAA / Govt-Backed",
        "ytm_mid": 5.50,
        "ytm_label": "4.80% – 6.20% (Tax-Free)",
        "tax_type": "tax_free_coupon",
        "where_to_buy": "NSE/BSE Secondary Market / GoldenPi / BondDekho",
        "note": "NO new primary issues since FY16; coupon is 100% TAX-FREE (0% TDS)! Unbeatable ONLY for 30% slab (~8.0% pre-tax equiv). Check clean/dirty price & YTM before buying.",
    },
    {
        "name": "10-Year Dated G-Sec (Central Govt Bond)",
        "category": "Central Govt Sovereign",
        "tenure_label": "5 – 10+ Years",
        "tenure_months": 120,
        "rating": "Sovereign (Zero Default)",
        "ytm_mid": 6.70,
        "ytm_label": "6.60% – 7.35%",
        "tax_type": "debt",
        "where_to_buy": "RBI Retail Direct / Groww / Zerodha Coin",
        "note": "Benchmark safety; can earn bonus capital gains if RBI cuts rates in future.",
    },
    {
        "name": "Treasury Bills (91 / 182 / 364-Day T-Bills)",
        "category": "Short-Term Govt Security",
        "tenure_label": "3 – 12 Months",
        "tenure_months": 6,
        "rating": "Sovereign (Zero Default)",
        "ytm_mid": 5.65,
        "ytm_label": "5.35% – 5.95%",
        "tax_type": "debt",
        "where_to_buy": "RBI Retail Direct / Zerodha / Groww",
        "note": "Zero-coupon discount bond; ultra-safe short-term parking for 3M–12M goals.",
    },
    {
        "name": "Top Bank FDs (Post Dec 2026 Repo Hike to 6.00%)",
        "category": "Bank Fixed Deposit",
        "tenure_label": "1 – 5 Years",
        "tenure_months": 24,
        "rating": "DICGC Insured ≤₹5L/bank",
        "ytm_mid": 6.75,
        "ytm_label": "6.25% – 7.25% (Sr +0.5%)",
        "tax_type": "debt",
        "where_to_buy": "ICICI / HDFC / SBI / Small Finance Banks (up to 7.75%)",
        "note": "Simple & guaranteed; interest is taxed yearly at slab even before maturity (worse for compounding than debt MFs).",
    },
    {
        "name": "54EC / Sec 85 CGTE Capital Gain Bonds (REC/PFC/IRFC)",
        "category": "Capital-Gain Tax Exemption Bond",
        "tenure_label": "5 Years Strict Lock-in",
        "tenure_months": 60,
        "rating": "AAA PSU",
        "ytm_mid": 5.25,
        "ytm_label": "5.25% p.a. (fixed)",
        "tax_type": "debt",
        "where_to_buy": "PFC / REC / IRFC / Bank Portals",
        "note": "Use ONLY within 6 months of selling land/property to save 12.5% LTCG tax (max ₹50L/FY). Coupon interest itself IS taxable.",
    },
]

HORIZON_PLAYBOOK = [
    {
        "duration": "1 – 3 Months",
        "goal": "Emergency cash, rent/fee, short parking",
        "low_tax_pick": "SBI Overnight / Parag Parikh Liquid MF / HDFC Liquid",
        "high_tax_pick": "Invesco India Arbitrage Fund (if ≥3M) or Liquid MF (for <1M)",
        "expected_return": "5.8% – 6.8% p.a.",
        "risk": "Very Low",
        "exit_rule": "Redeem anytime (check ≤7-day graded exit load on Liquid; ≤15-day on Arbitrage)",
    },
    {
        "duration": "3 – 12 Months",
        "goal": "Upcoming travel, gadget, tax reserve",
        "low_tax_pick": "HDFC Money Market MF / 182–364D T-Bills",
        "high_tax_pick": "Invesco / Kotak Arbitrage Fund (20.8% STCG vs 31.2% slab!)",
        "expected_return": "6.0% – 7.2% p.a.",
        "risk": "Low",
        "exit_rule": "Switch out 3–5 business days before cash is needed",
    },
    {
        "duration": "1 – 2 Years",
        "goal": "Down payment buffer, short goal",
        "low_tax_pick": "HDFC Corporate Bond MF / AAA Bonds (7.9%) / Bank FD",
        "high_tax_pick": "Arbitrage Fund held >12M (₹1.25L/yr profit = 0% TAX!) + 20% Equity Savings",
        "expected_return": "6.8% – 8.5% p.a.",
        "risk": "Low – Moderate",
        "exit_rule": "MUST cross 366 days to unlock 12.5% LTCG & ₹1.25L exemption",
    },
    {
        "duration": "2 – 3 Years",
        "goal": "Car, wedding, medium milestone",
        "low_tax_pick": "60% AAA Corporate Bond / SDLs + 40% Equity Savings / Gold ETF",
        "high_tax_pick": "50% Equity Savings MF + 30% Arbitrage + 20% Tax-Free PSU Bonds / Gold ETF",
        "expected_return": "8.0% – 10.5% p.a.",
        "risk": "Moderate",
        "exit_rule": "Start STP out into Liquid/Arbitrage 6 months before goal date!",
    },
    {
        "duration": "3 – 5 Years",
        "goal": "Home down payment, wealth core",
        "low_tax_pick": "40% Balanced Advantage + 30% Nifty 50 Index + 20% FRSB (8.05%) + 10% Gold ETF",
        "high_tax_pick": "40% Balanced Advantage + 30% Flexi Cap + 20% Tax-Free PSU Bonds + 10% Gold ETF",
        "expected_return": "10.0% – 13.0% p.a.",
        "risk": "Moderate – High",
        "exit_rule": "Harvest ₹1.25L equity LTCG every March 25–30; de-risk 12M before target",
    },
    {
        "duration": "5+ Years (Wealth)",
        "goal": "Financial freedom, kids, retirement",
        "low_tax_pick": "40% Nifty 50 Index + 30% Parag Parikh Flexi Cap + 20% Midcap 150 + 10% Gold",
        "high_tax_pick": "Same core + add 10% Small Cap SIP & tax-loss/₹1.25L gain harvesting yearly",
        "expected_return": "12.0% – 15.0% p.a.",
        "risk": "High (smoothed over 5–10Y)",
        "exit_rule": "Never panic-sell crashes; step-up SIP +10% every year; shift via STP near goal",
    },
]

TIMING_RULES = [
    {"window": "09:00 – 09:15 AM IST", "title": "Pre-Open Discovery", "action": "Watch global cues & gap-up/down levels. Do NOT place market orders."},
    {"window": "09:15 – 09:30 AM IST", "title": "Avoid Noise Trap", "action": "Highest fake breakouts & wide spreads. Wait for the first 15-min candle to close."},
    {"window": "09:30 – 10:15 AM IST", "title": "Swing Entry Window #1", "action": "Place LIMIT orders near Entry Zone once volume confirms above VWAP/support."},
    {"window": "02:45 – 03:25 PM IST", "title": "Best Confirmation Entry/Exit", "action": "Institutions lock daily closes. Best time for Medium/Long entries & T1/SL exits."},
    {"window": "Before 02:30 PM IST", "title": "Mutual Fund Same-Day NAV", "action": "Groww/UPI orders need realization before 3:00 PM IST (2:00 PM cutoff for Liquid/Overnight)."},
    {"window": "5th / 15th Monthly", "title": "Ideal SIP Automation", "action": "Just after salary credit. Over 5+ years, SIP date matters far less than staying invested."},
    {"window": "25 – 30 March Yearly", "title": "Free Tax-Harvesting Window", "action": "Sell & rebuy equity MFs to book up to ₹1.25L LTCG profit at 0% tax legally!"},
    {"window": "When NIFTY RSI < 38", "title": "Bonus Dip-Buy Trigger", "action": "Deploy extra reserve cash in 2–3 tranches into Nifty 50 BeES / Flexi Cap."},
]

TAX_RULES_2026 = {
    "regime": "Income Tax Act, 2025 / FY 2026-27",
    "rebate_87a_limit": "₹12,00,000 net taxable income (New Regime = ₹0 tax on normal slab income!)",
    "equity_stcg": "20% + 4% cess (20.8%) if held ≤ 12 months",
    "equity_ltcg": "12.5% + 4% cess (13%) on gains > ₹1,25,000/FY if held > 12 months",
    "debt_mf": "Slab rate + 4% cess (units bought on/after 1 Apr 2023) — tax deferred till sale",
    "gold_etf": "Slab ≤ 12M | 12.5% + cess > 12M (no ₹1.25L exemption)",
    "gold_mf": "Slab ≤ 24M | 12.5% + cess > 24M (no ₹1.25L exemption)",
    "tax_free_bonds": "0% tax on coupon interest (Sec 10(15)); capital gains if sold early remain taxable",
}

FUTURE_ROADMAP = [
    {"title": "Daily Weekday Cron (08:45 & 16:00 IST)", "status": "LIVE", "desc": "GitHub Actions refreshes NSE prices, AMFI NAVs, Entry/Exit signals, report & dashboard 100% free."},
    {"title": "Groww-Style Interactive Dashboard", "status": "LIVE", "desc": "Explore, Signals, MF Tax ON/OFF, Bonds Tax-Equiv Yield, SIP Step-Up Calc & Paper Trading."},
    {"title": "Telegram Mobile Alerts", "status": "LIVE (Optional)", "desc": "Add TELEGRAM_BOT_TOKEN & TELEGRAM_CHAT_ID in GitHub Secrets for automatic morning/evening pings."},
    {"title": "Earnings, Results & Dividend Calendar", "status": "PLANNED", "desc": "Auto-flag upcoming quarterly results so swing trades avoid surprise overnight gaps."},
    {"title": "NSE F&O Chain & PCR Mood Gauge", "status": "PLANNED", "desc": "Add Nifty Put-Call Ratio, Max Pain & India VIX fear/greed gauge for better timing."},
    {"title": "SEBI-Compliant Broker Watchlist Sync", "status": "PLANNED", "desc": "Read-only holdings sync via official broker API (Kite/Upstox/Groww API when available) for real XIRR & tax-harvest alerts."},
]
