import html
import os
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import yfinance as yf

# ==============================================================================
# PAGE CONFIG & INSTITUTIONAL DESIGN SYSTEM (CSS)
# ==============================================================================
st.set_page_config(
    page_title="OpenQuant | Institutional Strategy Terminal",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
    --bg-canvas: #090C10;
    --bg-surface: #0F141C;
    --bg-elevated: #151C27;
    --border-subtle: rgba(255, 255, 255, 0.08);
    --text-primary: #F1F5F9;
    --text-secondary: #94A3B8;
    --text-muted: #64748B;
    --accent-emerald: #10B981;
    --accent-amber: #F59E0B;
    --accent-cyan: #38BDF8;
    --accent-rose: #F43F5E;
}

/* Global Canvas & Typography */
html, body, [class*="css"], .stApp {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    background-color: var(--bg-canvas) !important;
    color: var(--text-primary) !important;
    -webkit-font-smoothing: antialiased;
}

/* Hide Default Streamlit Chrome */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header[data-testid="stHeader"] {
    background: rgba(9, 12, 16, 0.85) !important;
    backdrop-filter: blur(12px);
    border-bottom: 1px solid var(--border-subtle);
}

/* Main Container Padding */
.block-container {
    padding-top: 2.2rem !important;
    padding-bottom: 3rem !important;
    padding-left: 2.2rem !important;
    padding-right: 2.2rem !important;
    max-width: 1520px !important;
}

/* Sidebar Refinement */
section[data-testid="stSidebar"] {
    background-color: #0C1017 !important;
    border-right: 1px solid var(--border-subtle) !important;
}
section[data-testid="stSidebar"] .block-container {
    padding-top: 1.5rem !important;
}

/* Style Native Streamlit Bordered Containers as Sleek Institutional Cards */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: var(--bg-surface) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 14px !important;
    padding: 6px 10px !important;
}

/* Top Brand Header */
.oq-topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 14px 20px;
    background: linear-gradient(135deg, rgba(15, 20, 28, 0.96), rgba(21, 28, 39, 0.85));
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    margin-bottom: 20px;
    flex-wrap: wrap;
    gap: 12px;
}
.oq-brand {
    display: flex;
    align-items: center;
    gap: 12px;
}
.oq-logo-mark {
    width: 36px;
    height: 36px;
    border-radius: 9px;
    background: linear-gradient(135deg, #10B981, #0EA5E9);
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: 'JetBrains Mono', monospace;
    font-weight: 700;
    font-size: 15px;
    color: #06090D;
    box-shadow: 0 0 22px rgba(16, 185, 129, 0.22);
}
.oq-brand-title {
    font-size: 18px;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: #F8FAFC;
    line-height: 1.2;
}
.oq-brand-sub {
    font-size: 12px;
    color: var(--text-secondary);
    letter-spacing: 0.01em;
}
.oq-status-pill {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    padding: 6px 12px;
    border-radius: 999px;
    background: rgba(16, 185, 129, 0.1);
    border: 1px solid rgba(16, 185, 129, 0.25);
    color: #34D399;
    font-size: 12px;
    font-weight: 500;
    font-family: 'JetBrains Mono', monospace;
}
.oq-status-dot {
    width: 7px;
    height: 7px;
    border-radius: 50%;
    background: #10B981;
    box-shadow: 0 0 8px #10B981;
}

/* Section Labels */
.oq-section-label {
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.09em;
    color: var(--text-muted);
    margin-bottom: 8px;
    margin-top: 6px;
}

/* Strategy Tearsheet Hero Card */
.oq-hero {
    background: linear-gradient(180deg, #111722 0%, #0D121A 100%);
    border: 1px solid var(--border-subtle);
    border-radius: 14px;
    padding: 22px 26px;
    margin-top: 18px;
    margin-bottom: 16px;
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    flex-wrap: wrap;
    gap: 16px;
}
.oq-hero-id {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    font-weight: 600;
    color: var(--accent-cyan);
    background: rgba(56, 189, 248, 0.1);
    border: 1px solid rgba(56, 189, 248, 0.22);
    padding: 3px 10px;
    border-radius: 6px;
    display: inline-block;
    margin-bottom: 8px;
}
.oq-hero-title {
    font-size: 24px;
    font-weight: 700;
    letter-spacing: -0.025em;
    color: #F8FAFC;
    margin: 0 0 10px 0;
    line-height: 1.25;
}
.oq-chip-row {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
}
.oq-chip {
    font-size: 11px;
    font-weight: 500;
    color: #CBD5E1;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.08);
    padding: 3px 9px;
    border-radius: 999px;
}
.oq-grade-box {
    text-align: right;
    background: rgba(255, 255, 255, 0.025);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 12px 18px;
    min-width: 148px;
}
.oq-grade-label {
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 0.09em;
    color: var(--text-muted);
    margin-bottom: 2px;
}
.oq-grade-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 28px;
    font-weight: 700;
    line-height: 1.1;
}
.oq-grade-sub {
    font-family: 'JetBrains Mono', monospace;
    font-size: 12px;
    color: var(--text-secondary);
    margin-top: 3px;
}

/* Custom KPI Grid */
.oq-kpi-grid {
    display: grid;
    grid-template-columns: repeat(6, minmax(0, 1fr));
    gap: 12px;
    margin-bottom: 20px;
}
@media (max-width: 1100px) {
    .oq-kpi-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
}
@media (max-width: 640px) {
    .oq-kpi-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
.oq-kpi-card {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 11px;
    padding: 14px 16px;
    transition: border-color 0.2s ease, transform 0.2s ease;
}
.oq-kpi-card:hover {
    border-color: rgba(255, 255, 255, 0.16);
    transform: translateY(-1px);
}
.oq-kpi-label {
    font-size: 11px;
    font-weight: 500;
    color: var(--text-secondary);
    margin-bottom: 6px;
    letter-spacing: 0.01em;
}
.oq-kpi-val {
    font-family: 'JetBrains Mono', monospace;
    font-size: 20px;
    font-weight: 600;
    color: var(--text-primary);
    letter-spacing: -0.02em;
}
.oq-kpi-delta {
    font-size: 11px;
    color: var(--text-muted);
    margin-top: 4px;
    font-family: 'JetBrains Mono', monospace;
}

/* Chart Header Bar Inside Native Bordered Containers */
.oq-card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    padding: 4px 6px 2px 6px;
}
.oq-card-title {
    font-size: 15px;
    font-weight: 600;
    color: #F1F5F9;
    letter-spacing: -0.01em;
}
.oq-card-badge {
    font-family: 'JetBrains Mono', monospace;
    font-size: 11px;
    color: var(--text-secondary);
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid var(--border-subtle);
    padding: 3px 10px;
    border-radius: 999px;
}

/* Literature Cards */
.oq-lit-card {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    padding: 18px 20px;
}
.oq-lit-title {
    font-size: 15px;
    font-weight: 600;
    color: #F8FAFC;
    margin-bottom: 8px;
    line-height: 1.4;
}
.oq-lit-meta {
    font-size: 12px;
    color: var(--text-secondary);
    margin-bottom: 14px;
    line-height: 1.6;
}
.oq-btn-row {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}
.oq-link-btn {
    display: inline-block;
    padding: 7px 13px;
    border-radius: 8px;
    font-size: 12px;
    font-weight: 500;
    text-decoration: none !important;
    background: rgba(56, 189, 248, 0.1);
    color: #38BDF8 !important;
    border: 1px solid rgba(56, 189, 248, 0.25);
    transition: all 0.15s ease;
}
.oq-link-btn:hover {
    background: rgba(56, 189, 248, 0.2);
    border-color: rgba(56, 189, 248, 0.5);
}
.oq-link-btn-sec {
    background: rgba(255, 255, 255, 0.04);
    color: #E2E8F0 !important;
    border: 1px solid rgba(255, 255, 255, 0.12);
}
.oq-link-btn-sec:hover {
    background: rgba(255, 255, 255, 0.09);
}

/* Refine Streamlit Native Tabs into Segmented Control */
.stTabs [data-baseweb="tab-list"] {
    gap: 6px;
    background-color: var(--bg-surface);
    padding: 5px;
    border-radius: 10px;
    border: 1px solid var(--border-subtle);
    width: fit-content;
}
.stTabs [data-baseweb="tab"] {
    height: 36px;
    padding: 0 16px;
    border-radius: 7px;
    color: var(--text-secondary) !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    background: transparent !important;
    border: none !important;
}
.stTabs [aria-selected="true"] {
    background-color: #1E293B !important;
    color: #F8FAFC !important;
}
.stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"] {
    display: none !important;
}

/* Refine Inputs & Selectboxes */
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div {
    background-color: var(--bg-surface) !important;
    border-color: var(--border-subtle) !important;
    border-radius: 9px !important;
    color: var(--text-primary) !important;
}
div[data-baseweb="input"] > div:focus-within,
div[data-baseweb="select"] > div:focus-within {
    border-color: rgba(56, 189, 248, 0.5) !important;
    box-shadow: 0 0 0 1px rgba(56, 189, 248, 0.25) !important;
}

/* Refine Expanders */
div[data-testid="stExpander"] {
    background-color: var(--bg-surface) !important;
    border: 1px solid var(--border-subtle) !important;
    border-radius: 10px !important;
    margin-bottom: 8px !important;
}
div[data-testid="stExpander"] summary {
    font-size: 13px !important;
    font-weight: 500 !important;
    color: #E2E8F0 !important;
}

/* Dataframe Container */
div[data-testid="stDataFrame"] {
    border: 1px solid var(--border-subtle);
    border-radius: 12px;
    overflow: hidden;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

CSV_FILE = "strategies_master.csv"
RAW_TXT_FILE = "Untitled document.txt"

# ==============================================================================
# CURATED FOUNDATIONAL STRATEGIES & PARSER
# ==============================================================================
MASTER_STRATEGIES = [
    {"ID": "#0001", "Title": "Asset Class Trend-Following", "Reb": "Monthly", "Markets": "Equities, Bonds, Commodities, REITs", "Paper_Ret": 11.27, "Paper_Vol": 6.87, "Keywords": "momentum, asset class picking, trend-following", "Type": "trend", "Assets": "SPY,EFA,BND,VNQ,GSG", "Paper": "Mebane Faber (2007) - A Quantitative Approach to Tactical Asset Allocation", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=962461", "QP_URL": "https://quantpedia.com/strategies/asset-class-trend-following"},
    {"ID": "#0002", "Title": "Momentum Asset Allocation Strategy", "Reb": "Monthly", "Markets": "Equities, Bonds, Commodities, REITs", "Paper_Ret": 14.49, "Paper_Vol": 11.00, "Keywords": "momentum, asset class picking, rotational system", "Type": "top2", "Assets": "SPY,EFA,BND,VNQ,GSG", "Paper": "Gary Antonacci (2012) - Risk Premia Harvesting Through Dual Momentum", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2042750", "QP_URL": "https://quantpedia.com/strategies/asset-class-momentum-rotational-system"},
    {"ID": "#0003", "Title": "Sector Momentum - Rotational System", "Reb": "Monthly", "Markets": "Equities", "Paper_Ret": 13.94, "Paper_Vol": 18.38, "Keywords": "momentum, rotational system, sector picking", "Type": "top2", "Assets": "XLK,XLF,XLE,XLV,XLI,XLP,XLY", "Paper": "Moskowitz & Grinblatt (1999) - Do Industries Explain Momentum?", "Paper_URL": "https://www.jstor.org/stable/222491", "QP_URL": "https://quantpedia.com/strategies/sector-momentum-rotational-system"},
    {"ID": "#0004", "Title": "Overnight Anomaly", "Reb": "Intraday", "Markets": "Equities", "Paper_Ret": 14.00, "Paper_Vol": 12.50, "Keywords": "market timing, seasonality", "Type": "trend", "Assets": "SPY,QQQ", "Paper": "Cooper, Cliff, & Gulen (2008) - Return Differences Between Trading and Non-Trading Hours", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1004081", "QP_URL": "https://quantpedia.com/strategies/overnight-anomaly"},
    {"ID": "#0005", "Title": "FX Carry Trade", "Reb": "Monthly", "Markets": "Currencies", "Paper_Ret": 7.27, "Paper_Vol": 9.60, "Keywords": "carry trade, FX anomaly, forex system, factor investing, smart beta", "Type": "top2", "Assets": "UUP,FXA,FXE,FXY,FXB", "Paper": "Lustig, Roussanov, & Verdelhan (2011) - Common Risk Factors in Currency Markets", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1269446", "QP_URL": "https://quantpedia.com/strategies/fx-carry-trade"},
    {"ID": "#0006", "Title": "Bond Carry Strategy", "Reb": "Monthly", "Markets": "Bonds", "Paper_Ret": 9.91, "Paper_Vol": 8.63, "Keywords": "carry trade, factor investing, smart beta", "Type": "top2", "Assets": "TLT,IEF,HYG,LQD,EMB", "Paper": "Koijen, Moskowitz, Pedersen, & Vrugt (2018) - Carry", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2298565", "QP_URL": "https://quantpedia.com/strategies/bond-carry-strategy"},
    {"ID": "#0007", "Title": "Low Volatility Factor Effect in Stocks", "Reb": "Monthly", "Markets": "Equities", "Paper_Ret": 11.30, "Paper_Vol": 10.10, "Keywords": "stock picking, volatility effect, factor investing, smart beta", "Type": "trend", "Assets": "USMV,SPLV,SPY", "Paper": "Blitz & van Vliet (2007) - The Volatility Effect: Lower Risk Without Lower Return", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=980865", "QP_URL": "https://quantpedia.com/strategies/low-volatility-factor-effect-in-stocks"},
    {"ID": "#0008", "Title": "Currency Momentum Factor", "Reb": "Monthly", "Markets": "Currencies", "Paper_Ret": 7.61, "Paper_Vol": 10.22, "Keywords": "momentum, FX anomaly, forex system, factor investing, smart beta", "Type": "top2", "Assets": "UUP,FXE,FXY,FXA,FXC", "Paper": "Menkhoff, Sarno, Schmeling, & Schrimpf (2012) - Currency Momentum Strategies", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1409822", "QP_URL": "https://quantpedia.com/strategies/currency-momentum-factor"},
    {"ID": "#0009", "Title": "Currency Value Factor - PPP Strategy", "Reb": "Quarterly", "Markets": "Currencies", "Paper_Ret": 7.82, "Paper_Vol": 9.33, "Keywords": "FX anomaly, forex system, value, factor investing, smart beta", "Type": "valmom", "Assets": "UUP,FXE,FXY,FXB,FXA", "Paper": "Asness, Moskowitz, & Pedersen (2013) - Value and Momentum Everywhere (FX Value)", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2174501", "QP_URL": "https://quantpedia.com/strategies/currency-value-factor-ppp-strategy"},
    {"ID": "#0010", "Title": "Sector Rotation based on Monetary Policy", "Reb": "Yearly", "Markets": "Equities", "Paper_Ret": 15.82, "Paper_Vol": 15.50, "Keywords": "sector picking, monetary policy", "Type": "top2", "Assets": "XLF,XLK,XLV,XLP,XLU", "Paper": "Conover, Jensen, Johnson, & Mercer (2008) - Sector Rotation and Monetary Conditions", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=936946", "QP_URL": "https://quantpedia.com/strategies/sector-rotation-based-on-monetary-policy"},
    {"ID": "#0011", "Title": "Stock Return Reversal within Industries", "Reb": "Monthly", "Markets": "Equities", "Paper_Ret": 16.78, "Paper_Vol": 12.91, "Keywords": "stock picking, reversal, equity long short", "Type": "rev_dip", "Assets": "XLK,XLF,XLE,XLV,XLI", "Paper": "Hameed & Mian (2015) - Industries and Stock Return Reversals", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2163621", "QP_URL": "https://quantpedia.com/strategies/stock-return-reversal-within-industries"},
    {"ID": "#0012", "Title": "Pairs Trading with Stocks", "Reb": "Daily", "Markets": "Equities", "Paper_Ret": 11.16, "Paper_Vol": 5.85, "Keywords": "equity long short, pairs trading, arbitrage", "Type": "rev_dip", "Assets": "SPY,QQQ,IWM,DIA", "Paper": "Gatev, Goetzmann, & Rouwenhorst (2006) - Pairs Trading: Performance of a Relative-Value Rule", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=141615", "QP_URL": "https://quantpedia.com/strategies/pairs-trading-with-stocks"},
    {"ID": "#0013", "Title": "Short Term Reversal Effect in Stocks", "Reb": "Weekly", "Markets": "Equities", "Paper_Ret": 16.25, "Paper_Vol": 14.94, "Keywords": "stock picking, reversal, equity long short, factor investing, smart beta", "Type": "rev_dip", "Assets": "SPY,QQQ,SMH,XBI", "Paper": "Jegadeesh (1990) - Evidence of Predictable Behavior of Security Returns", "Paper_URL": "https://www.jstor.org/stable/2328797", "QP_URL": "https://quantpedia.com/strategies/short-term-reversal-in-stocks"},
    {"ID": "#0014", "Title": "Momentum Factor Effect in Stocks", "Reb": "Monthly", "Markets": "Equities", "Paper_Ret": 8.30, "Paper_Vol": 16.60, "Keywords": "momentum, stock picking, momentum in stocks, factor investing, smart beta", "Type": "top2", "Assets": "MTUM,QQQ,SPY,IWM", "Paper": "Jegadeesh & Titman (1993) - Returns to Buying Winners and Selling Losers", "Paper_URL": "https://www.jstor.org/stable/2329002", "QP_URL": "https://quantpedia.com/strategies/momentum-factor-effect-in-stocks"},
    {"ID": "#0015", "Title": "Momentum Factor Effect in Country Equity Indexes", "Reb": "Monthly", "Markets": "Equities", "Paper_Ret": 17.70, "Paper_Vol": 15.20, "Keywords": "momentum, rotational system, country picking, factor investing, smart beta", "Type": "top2", "Assets": "SPY,EWJ,EWG,EWU,FXI,EWZ", "Paper": "Bhojraj & Swaminathan (2006) - Macromomentum: Returns Predictability in International Equity Indices", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=267991", "QP_URL": "https://quantpedia.com/strategies/momentum-factor-effect-in-country-equity-indexes"},
    {"ID": "#0016", "Title": "Reversal Effect in International Equity ETFs", "Reb": "3 Years", "Markets": "Equities", "Paper_Ret": 6.40, "Paper_Vol": 14.10, "Keywords": "rotational system, reversal, country picking, factor investing, smart beta", "Type": "valmom", "Assets": "SPY,EFA,VWO,EWJ,EWZ", "Paper": "Richards (1997) - Winner-Loser Reversals in National Stock Market Indices", "Paper_URL": "https://www.jstor.org/stable/2329472", "QP_URL": "https://quantpedia.com/strategies/mean-reversion-effect-in-country-equity-indexes"},
    {"ID": "#0017", "Title": "Momentum Effect in Anomalies/Trading Systems", "Reb": "Yearly", "Markets": "Equities", "Paper_Ret": 13.76, "Paper_Vol": 11.40, "Keywords": "momentum, factor investing, smart beta, factor allocation", "Type": "top2", "Assets": "MTUM,VLUE,QUAL,USMV,SIZE", "Paper": "Arnott, Clements, Kalesnik, & Linnainmaa (2019) - Factor Momentum", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3116974", "QP_URL": "https://quantpedia.com/strategies/momentum-effect-in-anomalies-trading-systems"},
    {"ID": "#0018", "Title": "Liquidity Effect in Stocks", "Reb": "Yearly", "Markets": "Equities", "Paper_Ret": 6.68, "Paper_Vol": 11.87, "Keywords": "stock picking, equity long short, liquidity risk premium, factor investing, smart beta", "Type": "trend", "Assets": "IWM,IJH,SPY", "Paper": "Ibbotson, Chen, Kim, & Hu (2013) - Liquidity as an Investment Style", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2008946", "QP_URL": "https://quantpedia.com/strategies/liquidity-effect-in-stocks"},
    {"ID": "#0019", "Title": "Dividend Month Anomaly", "Reb": "Monthly", "Markets": "Equities", "Paper_Ret": 17.90, "Paper_Vol": 20.00, "Keywords": "seasonality, stock picking, factor investing, smart beta", "Type": "trend", "Assets": "SCHD,VYM,DVY,SPY", "Paper": "Hartzmark & Solomon (2013) - The Dividend Month Premium", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1790634", "QP_URL": "https://quantpedia.com/strategies/dividend-month-anomaly"},
    {"ID": "#0020", "Title": "Volatility Risk Premium Effect", "Reb": "Monthly", "Markets": "Equities", "Paper_Ret": 26.00, "Paper_Vol": 19.00, "Keywords": "volatility effect, volatility premium, factor investing, smart beta", "Type": "trend", "Assets": "SVXY,PUTW,SPY,TLT", "Paper": "Bollerslev, Tauchen, & Zhou (2009) - Expected Stock Returns and Variance Risk Premia", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=976312", "QP_URL": "https://quantpedia.com/strategies/volatility-risk-premium-effect"},
    {"ID": "#0021", "Title": "Momentum Effect in Commodities", "Reb": "Monthly", "Markets": "Commodities", "Paper_Ret": 14.60, "Paper_Vol": 25.57, "Keywords": "momentum, rotational system, factor investing, smart beta", "Type": "top2", "Assets": "GLD,SLV,USO,DBA,GSG", "Paper": "Miffre & Rallis (2007) - Momentum Strategies in Commodity Futures Markets", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=929548", "QP_URL": "https://quantpedia.com/strategies/momentum-effect-in-commodities"},
    {"ID": "#0022", "Title": "Term Structure Effect in Commodities", "Reb": "Monthly", "Markets": "Commodities", "Paper_Ret": 11.73, "Paper_Vol": 23.84, "Keywords": "rotational system, term spread, factor investing, smart beta", "Type": "top2", "Assets": "DBC,USCI,GSG,GLD", "Paper": "Gorton, Hayashi, & Rouwenhorst (2012) - The Fundamentals of Commodity Futures Returns", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=996930", "QP_URL": "https://quantpedia.com/strategies/term-structure-effect-in-commodities"},
    {"ID": "#0023", "Title": "Momentum Combined with Term Structure in Commodities", "Reb": "Monthly", "Markets": "Commodities", "Paper_Ret": 21.80, "Paper_Vol": 27.60, "Keywords": "momentum, rotational system, term spread, factor investing, smart beta", "Type": "top2", "Assets": "DBC,USCI,GLD,SLV,USO", "Paper": "Fuertes, Miffre, & Rallis (2010) - Tactical Allocation in Commodity Futures Markets", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1195522", "QP_URL": "https://quantpedia.com/strategies/momentum-effect-combined-with-term-structure-in-commodities"},
    {"ID": "#0024", "Title": "Merger Arbitrage", "Reb": "Daily", "Markets": "Equities", "Paper_Ret": 6.86, "Paper_Vol": 4.72, "Keywords": "equity long short, arbitrage, factor investing, smart beta", "Type": "trend", "Assets": "MNA,USMV,SHY", "Paper": "Mitchell & Pulvino (2001) - Characteristics of Risk and Return in Risk Arbitrage", "Paper_URL": "https://www.jstor.org/stable/2697820", "QP_URL": "https://quantpedia.com/strategies/merger-arbitrage"},
    {"ID": "#0025", "Title": "Size Factor - Small Capitalization Stocks Premium", "Reb": "Yearly", "Markets": "Equities", "Paper_Ret": 6.10, "Paper_Vol": 25.60, "Keywords": "stock picking, equity long short, small cap, factor investing, smart beta", "Type": "trend", "Assets": "IWM,IJR,VB,SPY", "Paper": "Banz (1981) & Fama-French (1992) - The Relationship Between Return and Market Value of Common Stocks", "Paper_URL": "https://www.jstor.org/stable/2328882", "QP_URL": "https://quantpedia.com/strategies/small-capitalization-stocks-premium-anomaly"},
    {"ID": "#0026", "Title": "Value (Book-to-Market) Factor", "Reb": "Monthly", "Markets": "Equities", "Paper_Ret": 3.60, "Paper_Vol": 12.02, "Keywords": "stock picking, value, fundamental analysis, factor investing, smart beta", "Type": "valmom", "Assets": "VLUE,VTV,IWD,SPY", "Paper": "Fama & French (1992) - The Cross-Section of Expected Stock Returns", "Paper_URL": "https://www.jstor.org/stable/2329112", "QP_URL": "https://quantpedia.com/strategies/value-book-to-market-factor"},
    {"ID": "#0027", "Title": "Market Timing with Aggregate and Idiosyncratic Volatilities", "Reb": "Quarterly", "Markets": "Equities", "Paper_Ret": 20.07, "Paper_Vol": 37.80, "Keywords": "market timing, volatility effect", "Type": "vol_time", "Assets": "SPY,TLT", "Paper": "Guo & Savickas (2006) - Idiosyncratic Volatility, Stock Market Volatility, and Expected Stock Returns", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=480961", "QP_URL": "https://quantpedia.com/strategies/market-timing-with-aggregate-and-idiosyncratic-stock-volatilities"},
    {"ID": "#0028", "Title": "Value and Momentum Factors across Asset Classes", "Reb": "Monthly", "Markets": "Equities, Bonds, REITs", "Paper_Ret": 11.90, "Paper_Vol": 10.00, "Keywords": "momentum, asset class picking, value, factor investing, smart beta", "Type": "valmom", "Assets": "SPY,EFA,VNQ,GLD,BND", "Paper": "Asness, Moskowitz, & Pedersen (2013) - Value and Momentum Everywhere", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2174501", "QP_URL": "https://quantpedia.com/strategies/value-and-momentum-factors-across-asset-classes"},
    {"ID": "#0029", "Title": "Market Timing S&P 500 with VIX and COT Report", "Reb": "Weekly", "Markets": "Equities", "Paper_Ret": 9.70, "Paper_Vol": 11.00, "Keywords": "market timing, sentiment trading, alternative data", "Type": "vol_time", "Assets": "SPY,TLT", "Paper": "Giot (2005) & Briese (2008) - Commitments of Traders and Implied Volatility Timing", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=496262", "QP_URL": "https://quantpedia.com/strategies/market-timing-sp-500-with-vix-and-cot-report"},
    {"ID": "#0030", "Title": "Timing Commodities and S&P500 with COT Report", "Reb": "Weekly", "Markets": "Equities, Commodities", "Paper_Ret": 16.80, "Paper_Vol": 10.30, "Keywords": "asset class picking, market timing, sentiment trading, alternative data", "Type": "top2", "Assets": "SPY,DBC,GLD,TLT", "Paper": "De Roon, Nijman, & Veld (2000) - Hedging Pressure Effects in Futures Markets", "Paper_URL": "https://www.jstor.org/stable/222456", "QP_URL": "https://quantpedia.com/strategies/timing-commodities-and-sp500-with-cot-report"},
    {"ID": "#0031", "Title": "Market Seasonality Effect in World Equity Indexes", "Reb": "6 Months", "Markets": "Equities", "Paper_Ret": 8.80, "Paper_Vol": 13.50, "Keywords": "market timing, seasonality", "Type": "trend", "Assets": "SPY,EFA,EWJ,EWU", "Paper": "Bouman & Jacobsen (2002) - The Halloween Indicator, 'Sell in May and Go Away'", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=76248", "QP_URL": "https://quantpedia.com/strategies/market-seasonality-effect-in-world-equity-indexes"},
    {"ID": "#0032", "Title": "Combining Seasonality and Momentum in US Equity Sectors", "Reb": "Monthly", "Markets": "Equities", "Paper_Ret": 12.90, "Paper_Vol": 17.00, "Keywords": "momentum, rotational system, sector picking, seasonality, equity long short", "Type": "top2", "Assets": "XLK,XLF,XLE,XLV,XLI,XLP", "Paper": "Jacobsen & Visaltanachoti (2009) - The Halloween Effect in US Sectors", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=955639", "QP_URL": "https://quantpedia.com/strategies/combining-seasonality-and-momentum-in-us-equity-sectors"},
    {"ID": "#0033", "Title": "Post-Earnings Announcement Effect", "Reb": "Quarterly", "Markets": "Equities", "Paper_Ret": 15.00, "Paper_Vol": 14.00, "Keywords": "stock picking, fundamental analysis, earnings announcement", "Type": "top2", "Assets": "MTUM,QUAL,QQQ,SPY", "Paper": "Bernard & Thomas (1989) - Post-Earnings-Announcement Drift: Delayed Price Response", "Paper_URL": "https://www.jstor.org/stable/2491062", "QP_URL": "https://quantpedia.com/strategies/post-earnings-announcement-effect"},
    {"ID": "#0034", "Title": "Post-Loss/Profit Announcement Drift in Stocks", "Reb": "Daily", "Markets": "Equities", "Paper_Ret": 26.00, "Paper_Vol": 5.00, "Keywords": "stock picking, earnings announcement, trading earnings", "Type": "top2", "Assets": "QUAL,MTUM,SPY", "Paper": "Balakrishnan, Bartov, & Faurel (2010) - Post-Loss/Profit Announcement Drift", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1122990", "QP_URL": "https://quantpedia.com/strategies/post-loss-profit-announcement-drift-in-stocks"},
    {"ID": "#0035", "Title": "Insiders Trading Effect in Stocks", "Reb": "Yearly", "Markets": "Equities", "Paper_Ret": 7.70, "Paper_Vol": 15.00, "Keywords": "stock picking, insiders trading effect, alternative data", "Type": "trend", "Assets": "KNOW,SPY,IWM", "Paper": "Lakonishok & Lee (2001) - Are Insider Trades Informative?", "Paper_URL": "https://papers.ssrn.com/sol3/papers.cfm?abstract_id=165268", "QP_URL": "https://quantpedia.com/strategies/insiders-trading-effect-in-stocks"},
    {"ID": "#0036", "Title": "Net Payout Yield Effect", "Reb": "Yearly", "Markets": "Equities", "Paper_Ret": 22.13, "Paper_Vol": 15.50, "Keywords": "stock picking, value, fundamental analysis, factor investing", "Type": "trend", "Assets": "PKW,SCHD,SYLD,SPY", "Paper": "Boudoukh, Michaely, Richardson, & Roberts (2007) - On the Importance of Measuring Payout Yield", "Paper_URL": "https://www.jstor.org/stable/4123482", "QP_URL": "https://quantpedia.com/strategies/net-payout-yield-effect"},
    {"ID": "#0037", "Title": "Net Current Asset Value Effect", "Reb": "Yearly", "Markets": "Equities", "Paper_Ret": 31.19, "Paper_Vol": 18.00, "Keywords": "stock picking, value, fundamental analysis, factor investing", "Type": "valmom", "Assets": "IWN,VBR,VLUE,SPY", "Paper": "Benjamin Graham & Oppenheimer (1986) - Ben Graham's Net Current Asset Values", "Paper_URL": "https://www.jstor.org/stable/4478980", "QP_URL": "https://quantpedia.com/strategies/net-current-asset-value-effect"},
]

KNOWN_KEYWORDS = sorted(
    [
        "momentum in stocks", "asset class picking", "trend-following",
        "rotational system", "sector picking", "market timing", "seasonality",
        "carry trade", "FX anomaly", "forex system", "factor investing",
        "smart beta", "stock picking", "volatility effect", "equity long short",
        "pairs trading", "country picking", "factor allocation",
        "liquidity risk premium", "volatility premium", "term spread",
        "small cap", "fundamental analysis", "sentiment trading",
        "alternative data", "earnings announcement", "trading earnings",
        "insiders trading effect", "accruals effect", "fund picking",
        "short selling", "volume effect", "beta factor", "growth stocks",
        "bond timing", "spread trading", "cryptocurrencies", "machine learning",
        "ESG investing", "diversification", "monetary policy", "arbitrage",
        "reversal", "momentum", "value", "sentiment",
    ],
    key=len,
    reverse=True,
)

VALID_REBS = {
    "Monthly", "Quarterly", "Yearly", "Daily",
    "Intraday", "Weekly", "6 Months", "3 Years",
}


def split_concatenated_keywords(raw_kw):
  rem = raw_kw.strip()
  found = []
  for kw in KNOWN_KEYWORDS:
    if kw in rem:
      found.append(kw)
      rem = rem.replace(kw, " ")
  return ", ".join(found) if found else raw_kw.strip()


def assign_proxy_assets_and_type(markets_str, keywords_str, title_str):
  m_low = markets_str.lower()
  k_low = keywords_str.lower()
  t_low = title_str.lower()

  if "crypto" in m_low or "bitcoin" in t_low or "crypto" in t_low:
    if "equities" in m_low or "commodities" in m_low:
      assets = "BTC-USD,GLD,QQQ,SPY"
    else:
      assets = "BTC-USD,ETH-USD,SPY"
  elif (
      len(markets_str.split(",")) >= 3
      or "asset class" in k_low
      or "multi-asset" in t_low
  ):
    assets = "SPY,EFA,BND,VNQ,GLD"
  elif "currencies" in m_low:
    assets = "UUP,FXE,FXY,FXA,FXB"
  elif "commodities" in m_low and "equities" in m_low:
    assets = "SPY,DBC,GLD,USO,TLT"
  elif "commodities" in m_low:
    assets = "GLD,SLV,USO,DBA,DBC"
  elif "bonds" in m_low and "equities" in m_low:
    assets = "SPY,TLT,IEF,HYG,SHY"
  elif "bonds" in m_low:
    assets = "TLT,IEF,LQD,HYG,SHY"
  elif "reits" in m_low:
    assets = "VNQ,IYR,SCHH,SPY"
  elif "sector" in k_low or "industry" in t_low:
    assets = "XLK,XLF,XLE,XLV,XLI,XLP,XLU"
  elif any(
      w in k_low or w in t_low
      for w in ["country", "international", "china", "india", "european", "japanese"]
  ):
    assets = "SPY,EFA,VWO,EWJ,EWG,FXI"
  elif "small cap" in k_low or "smb" in t_low:
    assets = "IWM,IJR,VB,SPY"
  elif "value" in k_low or "hml" in t_low:
    assets = "VLUE,VTV,IWD,SPY"
  elif "volatility" in k_low or "vix" in t_low or "beta factor" in k_low:
    assets = "USMV,SPLV,SPY,TLT"
  else:
    assets = "MTUM,QUAL,VLUE,USMV,SPY"

  if "reversal" in k_low or "pairs trading" in k_low or "arbitrage" in k_low:
    stype = "rev_dip"
  elif "volatility" in k_low and "market timing" in k_low:
    stype = "vol_time"
  elif "value" in k_low:
    stype = "valmom"
  elif "trend-following" in k_low or "market timing" in k_low:
    stype = "trend"
  else:
    stype = "top2"

  return assets, stype


def sort_strategy_id(cid):
  if cid.startswith("#") and cid[1:].isdigit():
    return (0, int(cid[1:]))
  if cid.startswith("FF") and cid[2:].isdigit():
    return (1, int(cid[2:]))
  return (2, 0)


def parse_quantpedia_raw_text(raw_text):
  curated_map = {row["ID"]: row for row in MASTER_STRATEGIES}
  lines = [
      line.strip().lstrip("\ufeff")
      for line in raw_text.replace("\r\n", "\n").split("\n")
      if line.strip()
  ]

  id_pattern = re.compile(r"^(#\d{4}|\d{3,4}|ff\d{2})$", re.IGNORECASE)
  blocks = []
  curr_id = None
  curr_lines = []

  for line in lines:
    if id_pattern.match(line):
      if curr_id is not None:
        blocks.append((curr_id, curr_lines))
      raw_id = line
      if raw_id.isdigit():
        curr_id = f"#{int(raw_id):04d}"
      elif raw_id.lower().startswith("ff"):
        curr_id = raw_id.upper()
      else:
        curr_id = raw_id
      curr_lines = []
    else:
      if curr_id is not None:
        curr_lines.append(line)
  if curr_id is not None:
    blocks.append((curr_id, curr_lines))

  parsed_rows = {}
  for cid, b_lines in blocks:
    if cid in curated_map:
      parsed_rows[cid] = curated_map[cid]
      continue
    if not b_lines:
      continue

    title = b_lines[0]
    reb = "Monthly"
    markets = "Equities"
    pcts = []
    kw_raw = ""

    for item in b_lines[1:]:
      if item in VALID_REBS:
        reb = item
      elif item.endswith("%") and re.match(r"^-?\d+(\.\d+)?%$", item):
        pcts.append(float(item.replace("%", "")))
      else:
        mkt_matches = re.findall(
            r"Equities|Bonds|Commodities|REITs|Currencies|Crypto", item
        )
        if mkt_matches and "".join(mkt_matches) == item.replace(" ", ""):
          markets = ", ".join(mkt_matches)
        else:
          kw_raw += " " + item

    if len(pcts) >= 2:
      paper_ret, paper_vol = pcts[0], max(pcts[1], 1.0)
    elif len(pcts) == 1:
      paper_ret = pcts[0]
      paper_vol = 14.0
    else:
      paper_ret, paper_vol = 9.5, 14.0

    keywords = (
        split_concatenated_keywords(kw_raw)
        if kw_raw.strip()
        else "factor investing, smart beta"
    )
    assets, stype = assign_proxy_assets_and_type(markets, keywords, title)
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    qp_url = f"https://quantpedia.com/strategies/{slug}"
    paper_search_url = f"https://scholar.google.com/scholar?q={urllib.parse.quote(title + ' quantitative strategy')}"

    parsed_rows[cid] = {
        "ID": cid,
        "Title": title,
        "Reb": reb,
        "Markets": markets,
        "Paper_Ret": round(paper_ret, 2),
        "Paper_Vol": round(paper_vol, 2),
        "Keywords": keywords,
        "Type": stype,
        "Assets": assets,
        "Paper": f"Quantpedia Quantitative Factor Study — {title}",
        "Paper_URL": paper_search_url,
        "QP_URL": qp_url,
    }

  for row in MASTER_STRATEGIES:
    if row["ID"] not in parsed_rows:
      parsed_rows[row["ID"]] = row

  return sorted(parsed_rows.values(), key=lambda r: sort_strategy_id(r["ID"]))


def compute_openquant_score(row):
  ret = float(row["Paper_Ret"])
  vol = max(float(row["Paper_Vol"]), 4.0)
  sharpe = ret / vol

  p_sharpe = min(40.0, max(0.0, sharpe * 22.0))
  p_safety = max(5.0, 25.0 - max(0.0, (vol - 6.0) * 0.8))
  reb_map = {
      "Monthly": 20.0, "Quarterly": 19.0, "6 Months": 18.0, "Yearly": 18.0,
      "3 Years": 16.0, "Weekly": 14.0, "Daily": 9.0, "Intraday": 6.0,
  }
  p_exec = reb_map.get(row["Reb"], 15.0)
  mkt_count = len(str(row["Markets"]).split(","))
  p_div = min(15.0, 8.0 + mkt_count * 2.5)

  total = round(p_sharpe + p_safety + p_exec + p_div, 1)
  grade = (
      "A+" if total >= 82 else ("A" if total >= 74 else ("B+" if total >= 66 else "B"))
  )
  return total, grade


@st.cache_data(ttl=3600)
def load_strategy_database():
  script_dir = os.path.dirname(os.path.abspath(__file__))
  for base in [script_dir, ".", ".."]:
    csv_path = os.path.join(base, CSV_FILE)
    if os.path.exists(csv_path):
      df = pd.read_csv(csv_path)
      if len(df) >= 50:
        return df
  for base in [script_dir, ".", ".."]:
    txt_path = os.path.join(base, RAW_TXT_FILE)
    if os.path.exists(txt_path):
      with open(txt_path, "r", encoding="utf-8-sig", errors="ignore") as f:
        parsed_list = parse_quantpedia_raw_text(f.read())
      df = pd.DataFrame(parsed_list)
      try:
        df.to_csv(os.path.join(script_dir, CSV_FILE), index=False)
      except Exception:
        pass
      return df
  df = pd.DataFrame(MASTER_STRATEGIES)
  try:
    df.to_csv(os.path.join(script_dir, CSV_FILE), index=False)
  except Exception:
    pass
  return df


df_strats = load_strategy_database().copy()
for col in ["ID", "Title", "Reb", "Markets", "Keywords", "Type", "Assets", "Paper", "Paper_URL", "QP_URL"]:
  if col in df_strats.columns:
    df_strats[col] = df_strats[col].fillna("").astype(str)

scores_grades = df_strats.apply(compute_openquant_score, axis=1)
df_strats["OQ_Score"] = [sg[0] for sg in scores_grades]
df_strats["Rating"] = [sg[1] for sg in scores_grades]
df_strats["Paper_Sharpe"] = (
    df_strats["Paper_Ret"].astype(float)
    / df_strats["Paper_Vol"].astype(float).replace(0, 14.0)
).round(2)


# ==============================================================================
# DATA ENGINE & INSTITUTIONAL BACKTESTER
# ==============================================================================
@st.cache_data(ttl=3600, show_spinner=False)
def fetch_related_papers(title_query, keywords_query):
  papers = []
  try:
    clean_q = re.sub(
        r"[^a-zA-Z0-9 ]",
        "",
        f"{title_query} {str(keywords_query).split(',')[0]}",
    )
    terms = "+AND+".join(clean_q.split()[:4])
    url = f"http://export.arxiv.org/api/query?search_query=cat:q-fin*+AND+all:{terms}&start=0&max_results=4&sortBy=relevance"
    req = urllib.request.Request(
        url, headers={"User-Agent": "OpenQuantTerminal/8.5"}
    )
    with urllib.request.urlopen(req, timeout=5) as resp:
      root = ET.fromstring(resp.read())
    ns = {"atom": "http://www.w3.org/2005/Atom"}
    for entry in root.findall("atom:entry", ns):
      t = entry.find("atom:title", ns).text.strip().replace("\n", " ")
      s = entry.find("atom:summary", ns).text.strip().replace("\n", " ")
      pub = entry.find("atom:published", ns).text[:10]
      link = entry.find("atom:id", ns).text
      authors = [
          a.find("atom:name", ns).text for a in entry.findall("atom:author", ns)
      ]
      papers.append({
          "title": t,
          "authors": ", ".join(authors[:3]),
          "date": pub,
          "abstract": s[:280] + "...",
          "url": link,
          "pdf": link.replace("/abs/", "/pdf/") + ".pdf",
      })
  except Exception:
    pass
  return papers


@st.cache_data(ttl=3600, show_spinner=False)
def get_data(tickers, start_yr):
  """Downloads total-return adjusted prices and eliminates pre-inception flatlines."""
  t_list = list(tickers)
  has_non_crypto = any("-USD" not in t for t in t_list)
  try:
    raw = yf.download(
        t_list,
        start=f"{start_yr}-01-01",
        auto_adjust=True,
        progress=False,
        timeout=8,
    )
    if not raw.empty and "Close" in raw:
      pr = raw["Close"]
      if isinstance(pr, pd.Series):
        pr = pr.to_frame(name=t_list[0])
      elif isinstance(pr.columns, pd.MultiIndex):
        pr.columns = pr.columns.get_level_values(0)
      if has_non_crypto:
        pr = pr[pr.index.dayofweek < 5]
      pr = pr.ffill(limit=5).dropna(how="any")
      pr = pr[(pr > 0).all(axis=1)]
      if len(pr) > 260 and all(x in pr.columns for x in t_list):
        inception_date = pr.index[0].strftime("%Y-%m-%d")
        return pr[t_list], f"Live Market Feed · Inception {inception_date}"
  except Exception:
    pass
  dates = pd.date_range(start=f"{start_yr}-01-01", periods=2200, freq="B")
  sim = {
      t: 100
      * np.exp(
          np.cumsum(
              np.random.RandomState(abs(hash(t)) % 9999).normal(
                  0.00045, 0.011, len(dates)
              )
          )
      )
      for t in t_list
  }
  return pd.DataFrame(sim, index=dates), "Simulated Fallback Feed"


@st.cache_data(ttl=3600, show_spinner=False)
def run_bt(prices, stype, assets_tuple, reb_freq="Monthly", cash_rate_pa=4.2):
  """Runs backtest with dynamic warmup, intra-period weight drift, and Beta-Equivalent Benchmark."""
  assets = list(assets_tuple)
  rets = prices[assets].pct_change().fillna(0.0)
  sma = prices[assets].rolling(200).mean()
  target_w = pd.DataFrame(0.0, index=prices.index, columns=assets)

  warmup_bars = 205
  if stype == "trend":
    target_w = (prices[assets] > sma).astype(float) * (1.0 / len(assets))
  elif stype == "top2":
    m = prices[assets].pct_change(126)
    k = min(2, len(assets))
    target_w = (
        (m.rank(axis=1, ascending=False) <= k) & (prices[assets] > sma)
    ).astype(float) * (1.0 / k)
  elif stype == "rev_dip":
    m20 = prices[assets].pct_change(20)
    k = min(2, len(assets))
    target_w = (
        (m20.rank(axis=1, ascending=True) <= k) & (prices[assets] > sma)
    ).astype(float) * (1.0 / k)
  elif stype == "vol_time":
    vol20 = rets[assets[0]].rolling(20).std() * np.sqrt(252)
    calm = (vol20 < 0.22) & (prices[assets[0]] > sma[assets[0]])
    target_w[assets[0]] = np.where(calm, 1.0, 0.0)
    if len(assets) > 1:
      target_w[assets[1]] = np.where(~calm, 1.0, 0.0)
  else:
    score = (
        prices[assets].pct_change(252).rank(axis=1)
        + 0.5 * (-prices[assets].pct_change(500)).rank(axis=1)
    )
    k = min(3, len(assets))
    target_w = (
        (score.rank(axis=1, ascending=False) <= k) & (prices[assets] > sma)
    ).astype(float) / k
    warmup_bars = 505

  if len(prices) <= warmup_bars + 60:
    warmup_bars = min(205, max(20, len(prices) // 4))

  Valid = prices.index[warmup_bars:]
  sig_w = target_w.shift(1).fillna(0.0).loc[Valid]
  valid_rets = rets.loc[Valid]

  # Version-safe rebalance date finder (works across all pandas 1.x / 2.x / 3.x)
  if stype == "vol_time" or reb_freq in ("Daily", "Intraday"):
    reb_dates = set(Valid)
  else:
    idx_s = pd.Series(Valid, index=Valid)
    if reb_freq == "Weekly":
      iso = Valid.isocalendar()
      grp = iso.year.astype(str).values + "-" + iso.week.astype(str).values
      reb_dates = set(idx_s.groupby(grp).last().tolist())
    elif reb_freq == "Quarterly":
      reb_dates = set(idx_s.groupby([Valid.year, Valid.quarter]).last().tolist())
    elif reb_freq == "6 Months":
      half = (Valid.month - 1) // 6
      reb_dates = set(idx_s.groupby([Valid.year, half]).last().tolist())
    elif reb_freq == "Yearly":
      reb_dates = set(idx_s.groupby(Valid.year).last().tolist())
    elif reb_freq == "3 Years":
      yr3 = (Valid.year - Valid.year[0]) // 3
      reb_dates = set(idx_s.groupby(yr3).last().tolist())
    else:
      reb_dates = set(idx_s.groupby([Valid.year, Valid.month]).last().tolist())

  daily_cash = (1.0 + cash_rate_pa / 100.0) ** (1.0 / 252.0) - 1.0

  # Simulate Real Intra-Period Portfolio Weight Drift Between Rebalance Dates
  n_days = len(Valid)
  n_assets = len(assets)
  drifted_w = np.zeros((n_days, n_assets))
  cash_w_arr = np.zeros(n_days)
  strat_ret_arr = np.zeros(n_days)

  curr_w = sig_w.iloc[0].values.copy()
  curr_cash = max(0.0, 1.0 - curr_w.sum())

  for i, dt in enumerate(Valid):
    if i == 0 or dt in reb_dates:
      curr_w = sig_w.iloc[i].values.copy()
      curr_cash = max(0.0, 1.0 - curr_w.sum())

    drifted_w[i, :] = curr_w
    cash_w_arr[i] = curr_cash

    r_vec = valid_rets.iloc[i].values
    day_ret = np.dot(curr_w, r_vec) + curr_cash * daily_cash
    strat_ret_arr[i] = day_ret

    denom = 1.0 + day_ret
    if denom > 1e-9:
      curr_w = curr_w * (1.0 + r_vec) / denom
      curr_cash = curr_cash * (1.0 + daily_cash) / denom

  sr = pd.Series(strat_ret_arr, index=Valid)
  mkt_r = valid_rets.mean(axis=1)

  # Beta-Equivalent Benchmark Calculation
  strat_excess = sr - daily_cash
  mkt_excess = mkt_r - daily_cash
  mkt_var = mkt_excess.var()
  beta = strat_excess.cov(mkt_excess) / mkt_var if mkt_var > 1e-12 else 1.0

  beta_bench_r = daily_cash + beta * mkt_excess
  ann_alpha = ((sr - beta_bench_r).mean() * 252) * 100.0

  out = pd.DataFrame(
      {"Strat_Ret": sr, "Beta_Bench_Ret": beta_bench_r, "EW_Ret": mkt_r},
      index=Valid,
  )
  out["Strategy"] = 10000.0 * (1.0 + sr).cumprod()
  out["Beta_Bench"] = 10000.0 * (1.0 + beta_bench_r).cumprod()

  # Drawdown Series
  out["Strat_DD"] = (out["Strategy"] / out["Strategy"].cummax() - 1.0) * 100.0
  out["Bench_DD"] = (out["Beta_Bench"] / out["Beta_Bench"].cummax() - 1.0) * 100.0

  # Live Realized Statistics
  years = max(len(sr) / 252.0, 1e-3)
  cagr = ((out["Strategy"].iloc[-1] / 10000.0) ** (1.0 / years) - 1.0) * 100.0
  real_vol = sr.std() * np.sqrt(252) * 100.0
  real_sharpe = ((sr.mean() - daily_cash) / sr.std() * np.sqrt(252)) if sr.std() > 1e-9 else 0.0
  max_dd = out["Strat_DD"].min()

  stats = {
      "beta": float(beta),
      "alpha": float(ann_alpha),
      "cagr": float(cagr),
      "vol": float(real_vol),
      "sharpe": float(real_sharpe),
      "max_dd": float(max_dd),
  }

  weights_out = pd.DataFrame(drifted_w, index=Valid, columns=assets)
  weights_out["Cash (T-Bills)"] = cash_w_arr

  return out, weights_out, stats


# ==============================================================================
# PLOTLY INSTITUTIONAL CHART BUILDERS
# ==============================================================================
def style_plotly_base(fig, height=380, yaxis_title="", ticksuffix="", tickprefix=""):
  fig.update_layout(
      template="plotly_dark",
      paper_bgcolor="rgba(0,0,0,0)",
      plot_bgcolor="rgba(0,0,0,0)",
      height=height,
      margin=dict(l=12, r=14, t=34, b=16),
      font=dict(family="Inter, sans-serif", size=12, color="#94A3B8"),
      hovermode="x unified",
      hoverlabel=dict(
          bgcolor="#0F172A",
          bordercolor="rgba(255,255,255,0.12)",
          font=dict(family="JetBrains Mono, monospace", size=11, color="#F8FAFC"),
      ),
      legend=dict(
          orientation="h",
          yanchor="bottom",
          y=1.02,
          xanchor="left",
          x=0,
          bgcolor="rgba(0,0,0,0)",
          font=dict(size=12, color="#CBD5E1"),
      ),
      xaxis=dict(
          showgrid=False,
          showline=True,
          linecolor="rgba(255,255,255,0.08)",
          tickfont=dict(family="JetBrains Mono, monospace", size=11, color="#64748B"),
          showspikes=True,
          spikecolor="rgba(148, 163, 184, 0.35)",
          spikethickness=1,
          spikedash="dot",
          spikemode="across",
      ),
      yaxis=dict(
          title=yaxis_title,
          title_font=dict(size=11, color="#64748B"),
          gridcolor="rgba(255,255,255,0.05)",
          zerolinecolor="rgba(255,255,255,0.1)",
          tickfont=dict(family="JetBrains Mono, monospace", size=11, color="#94A3B8"),
          ticksuffix=ticksuffix,
          tickprefix=tickprefix,
      ),
  )
  return fig


def build_equity_chart(bt, strat_id, reb_label, beta_val):
  fig = go.Figure()
  fig.add_trace(
      go.Scatter(
          x=bt.index,
          y=bt["Strategy"],
          name=f"{strat_id} Strategy ({reb_label} Rebalance)",
          line=dict(color="#10B981", width=2.4),
          fill="tozeroy",
          fillcolor="rgba(16, 185, 129, 0.06)",
          hovertemplate="$%{y:,.0f}<extra></extra>",
      )
  )
  fig.add_trace(
      go.Scatter(
          x=bt.index,
          y=bt["Beta_Bench"],
          name=f"Beta-Equivalent Benchmark (β = {beta_val:.2f})",
          line=dict(color="#F59E0B", width=1.9, dash="dot"),
          hovertemplate="$%{y:,.0f}<extra></extra>",
      )
  )
  style_plotly_base(fig, height=390, yaxis_title="Portfolio Equity", tickprefix="$")
  fig.update_xaxes(
      rangeselector=dict(
          bgcolor="#151C27",
          activecolor="#1E293B",
          bordercolor="rgba(255,255,255,0.08)",
          borderwidth=1,
          font=dict(family="JetBrains Mono, monospace", size=11, color="#CBD5E1"),
          buttons=[
              dict(count=1, label="1Y", step="year", stepmode="backward"),
              dict(count=3, label="3Y", step="year", stepmode="backward"),
              dict(count=5, label="5Y", step="year", stepmode="backward"),
              dict(step="all", label="MAX"),
          ],
      )
  )
  return fig


def build_weights_chart(w_df):
  fig = go.Figure()
  palette = ["#38BDF8", "#10B981", "#A78BFA", "#F472B6", "#FB923C", "#2DD4BF", "#FACC15"]
  for idx, col in enumerate(w_df.columns):
    is_cash = col == "Cash (T-Bills)"
    fig.add_trace(
        go.Scatter(
            x=w_df.index,
            y=w_df[col] * 100.0,
            mode="lines",
            name=col,
            line=dict(
                color="#64748B" if is_cash else palette[idx % len(palette)],
                width=1.4 if is_cash else 2.0,
                dash="dot" if is_cash else "solid",
            ),
            hovertemplate="%{y:.1f}%<extra></extra>",
        )
    )
  fig.add_hline(
      y=0,
      line_dash="solid",
      line_color="rgba(248, 250, 252, 0.55)",
      line_width=1.2,
  )
  style_plotly_base(fig, height=340, yaxis_title="Portfolio Weight", ticksuffix="%")
  fig.update_yaxes(range=[-5, 105])
  return fig


def build_drawdown_chart(bt, strat_id):
  fig = go.Figure()
  fig.add_trace(
      go.Scatter(
          x=bt.index,
          y=bt["Strat_DD"],
          name=f"{strat_id} Drawdown",
          line=dict(color="#F43F5E", width=1.9),
          fill="tozeroy",
          fillcolor="rgba(244, 63, 94, 0.12)",
          hovertemplate="%{y:.2f}%<extra></extra>",
      )
  )
  fig.add_trace(
      go.Scatter(
          x=bt.index,
          y=bt["Bench_DD"],
          name="Beta Benchmark Drawdown",
          line=dict(color="#94A3B8", width=1.4, dash="dot"),
          hovertemplate="%{y:.2f}%<extra></extra>",
      )
  )
  style_plotly_base(fig, height=290, yaxis_title="Underwater Drawdown", ticksuffix="%")
  return fig


# ==============================================================================
# SIDEBAR CONTROLS
# ==============================================================================
with st.sidebar:
  st.markdown(
      """
      <div style="padding: 4px 0 14px 0; border-bottom: 1px solid rgba(255,255,255,0.07); margin-bottom: 16px;">
          <div style="font-size: 16px; font-weight: 700; color: #F8FAFC; letter-spacing: -0.02em;">OpenQuant Terminal</div>
          <div style="font-family: 'JetBrains Mono', monospace; font-size: 11px; color: #64748B; margin-top: 3px;">v8.5 · Institutional Edition</div>
      </div>
      """,
      unsafe_allow_html=True,
  )
  st.markdown('<div class="oq-section-label">Backtest Parameters</div>', unsafe_allow_html=True)
  start_yr = st.slider("Start Year", 2010, 2024, 2015)
  cash_rate = st.slider("Risk-Free T-Bill Rate (%)", 0.0, 6.0, 4.2, 0.1)

  st.markdown('<div class="oq-section-label" style="margin-top: 18px;">Universe Filters</div>', unsafe_allow_html=True)
  min_score = st.slider("Minimum Alpha Score", 40, 90, 55)

  all_markets = sorted(
      {m.strip() for row in df_strats["Markets"] for m in str(row).split(",") if m.strip()}
  )
  sel_markets = st.multiselect("Asset Classes", all_markets, default=[])

  all_rebs = sorted(df_strats["Reb"].unique().tolist())
  sel_rebs = st.multiselect("Rebalance Frequency", all_rebs, default=[])

  st.markdown(
      f"""
      <div style="margin-top: 24px; padding: 12px 14px; background: rgba(255,255,255,0.025); border: 1px solid rgba(255,255,255,0.07); border-radius: 10px;">
          <div style="font-size: 11px; color: #64748B; text-transform: uppercase; letter-spacing: 0.07em;">Indexed Strategies</div>
          <div style="font-family: 'JetBrains Mono', monospace; font-size: 20px; font-weight: 600; color: #F8FAFC; margin-top: 2px;">{len(df_strats):,}</div>
          <div style="font-size: 11px; color: #94A3B8; margin-top: 4px;">Beta-matched benchmarks · True weight drift</div>
      </div>
      """,
      unsafe_allow_html=True,
  )

# ==============================================================================
# TOP BRAND BAR
# ==============================================================================
st.markdown(
    f"""
    <div class="oq-topbar">
        <div class="oq-brand">
            <div class="oq-logo-mark">OQ</div>
            <div>
                <div class="oq-brand-title">OpenQuant Research Terminal</div>
                <div class="oq-brand-sub">Systematic Factor Screener · Risk-Matched Benchmarking · Live ETF Replication</div>
            </div>
        </div>
        <div class="oq-status-pill">
            <span class="oq-status-dot"></span>
            {len(df_strats):,} STRATEGIES LIVE
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_screener, tab_import = st.tabs(["Strategy Screener & Tearsheet", "Database Importer"])

# ==============================================================================
# TAB 1: SCREENER & INSTITUTIONAL TEARSHEET
# ==============================================================================
with tab_screener:
  s_col1, s_col2 = st.columns([3.5, 1.5])
  search_q = s_col1.text_input(
      "Search Universe",
      placeholder="Filter by ID, strategy name, market, or factor (e.g., #0001, carry, volatility, crypto, reversal)...",
      label_visibility="collapsed",
  ).strip().lower()

  sort_by = s_col2.selectbox(
      "Sort By",
      ["Strategy ID", "Alpha Score (High → Low)", "Paper Sharpe (High → Low)", "Paper Return (High → Low)"],
      label_visibility="collapsed",
  )

  # Apply Filters
  view_df = df_strats[df_strats["OQ_Score"] >= min_score].copy()
  if sel_rebs:
    view_df = view_df[view_df["Reb"].isin(sel_rebs)]
  if sel_markets:
    view_df = view_df[
        view_df["Markets"].apply(
            lambda m_str: any(m in m_str for m in sel_markets)
        )
    ]
  if search_q:
    view_df = view_df[
        view_df["Title"].str.lower().str.contains(search_q, regex=False)
        | view_df["Keywords"].str.lower().str.contains(search_q, regex=False)
        | view_df["ID"].str.lower().str.contains(search_q, regex=False)
        | view_df["Markets"].str.lower().str.contains(search_q, regex=False)
    ]

  if sort_by == "Alpha Score (High → Low)":
    view_df = view_df.sort_values("OQ_Score", ascending=False)
  elif sort_by == "Paper Sharpe (High → Low)":
    view_df = view_df.sort_values("Paper_Sharpe", ascending=False)
  elif sort_by == "Paper Return (High → Low)":
    view_df = view_df.sort_values("Paper_Ret", ascending=False)

  view_df = view_df.reset_index(drop=True)

  st.markdown(
      f'<div class="oq-section-label">Showing {len(view_df):,} matching strategies · Click any row to inspect tearsheet</div>',
      unsafe_allow_html=True,
  )

  event = st.dataframe(
      view_df[[
          "ID",
          "Title",
          "Rating",
          "OQ_Score",
          "Reb",
          "Markets",
          "Paper_Ret",
          "Paper_Vol",
          "Paper_Sharpe",
          "Keywords",
      ]],
      use_container_width=True,
      height=300,
      hide_index=True,
      on_select="rerun",
      selection_mode="single-row",
      column_config={
          "ID": st.column_config.TextColumn("ID", width="small"),
          "Title": st.column_config.TextColumn("Strategy Name", width="large"),
          "Rating": st.column_config.TextColumn("Grade", width="small"),
          "OQ_Score": st.column_config.ProgressColumn(
              "Alpha Score", min_value=0, max_value=100, format="%.1f"
          ),
          "Reb": st.column_config.TextColumn("Rebalance", width="small"),
          "Markets": st.column_config.TextColumn("Markets", width="medium"),
          "Paper_Ret": st.column_config.NumberColumn("Paper Ret", format="%.2f%%"),
          "Paper_Vol": st.column_config.NumberColumn("Paper Vol", format="%.2f%%"),
          "Paper_Sharpe": st.column_config.NumberColumn("Sharpe", format="%.2f"),
          "Keywords": st.column_config.TextColumn("Factor Tags", width="large"),
      },
  )

  selected_idx = (
      event.selection.rows[0]
      if (event and event.selection and event.selection.rows)
      else 0
  )

  if not view_df.empty:
    sel_row = view_df.iloc[selected_idx]
    assets = [x.strip() for x in str(sel_row["Assets"]).split(",") if x.strip()]

    with st.spinner(f"Loading live market replication for {sel_row['ID']}..."):
      pr, badge = get_data(tuple(assets), start_yr)
      bt, w_df, stats = run_bt(
          pr, sel_row["Type"], tuple(assets), reb_freq=sel_row["Reb"], cash_rate_pa=cash_rate
      )

    grade_color = (
        "#10B981" if sel_row["Rating"] in ("A+", "A")
        else ("#38BDF8" if sel_row["Rating"] == "B+" else "#F59E0B")
    )

    chips_html = "".join(
        f'<span class="oq-chip">{html.escape(tag.strip())}</span>'
        for tag in str(sel_row["Keywords"]).split(",")[:6]
        if tag.strip()
    )
    market_chips = "".join(
        f'<span class="oq-chip" style="border-color: rgba(16,185,129,0.28); color: #6EE7B7;">{html.escape(m.strip())}</span>'
        for m in str(sel_row["Markets"]).split(",")
        if m.strip()
    )

    # STRATEGY HERO CARD
    st.markdown(
        f"""
        <div class="oq-hero">
            <div style="flex: 1; min-width: 280px;">
                <span class="oq-hero-id">{html.escape(str(sel_row['ID']))} · {html.escape(str(sel_row['Reb']))} Rebalancing</span>
                <div class="oq-hero-title">{html.escape(str(sel_row['Title']))}</div>
                <div class="oq-chip-row">
                    {market_chips}
                    {chips_html}
                </div>
            </div>
            <div class="oq-grade-box">
                <div class="oq-grade-label">OpenQuant Grade</div>
                <div class="oq-grade-value" style="color: {grade_color};">{html.escape(str(sel_row['Rating']))}</div>
                <div class="oq-grade-sub">Score {sel_row['OQ_Score']:.1f} / 100</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # 6-CARD INSTITUTIONAL KPI BAR
    alpha_color = "#10B981" if stats["alpha"] >= 0 else "#F43F5E"
    cagr_color = "#10B981" if stats["cagr"] >= 0 else "#F43F5E"
    st.markdown(
        f"""
        <div class="oq-kpi-grid">
            <div class="oq-kpi-card">
                <div class="oq-kpi-label">Live Proxy CAGR</div>
                <div class="oq-kpi-val" style="color: {cagr_color};">{stats['cagr']:+.2f}%</div>
                <div class="oq-kpi-delta">Paper: {sel_row['Paper_Ret']:.2f}% p.a.</div>
            </div>
            <div class="oq-kpi-card">
                <div class="oq-kpi-label">Annualized Alpha (α)</div>
                <div class="oq-kpi-val" style="color: {alpha_color};">{stats['alpha']:+.2f}%</div>
                <div class="oq-kpi-delta">vs. Beta Benchmark</div>
            </div>
            <div class="oq-kpi-card">
                <div class="oq-kpi-label">Realized Beta (β)</div>
                <div class="oq-kpi-val">{stats['beta']:.2f}</div>
                <div class="oq-kpi-delta">Risk-Matched Exposure</div>
            </div>
            <div class="oq-kpi-card">
                <div class="oq-kpi-label">Live Sharpe Ratio</div>
                <div class="oq-kpi-val">{stats['sharpe']:.2f}</div>
                <div class="oq-kpi-delta">Paper Sharpe: {sel_row['Paper_Sharpe']:.2f}</div>
            </div>
            <div class="oq-kpi-card">
                <div class="oq-kpi-label">Realized Volatility</div>
                <div class="oq-kpi-val">{stats['vol']:.2f}%</div>
                <div class="oq-kpi-delta">Paper Vol: {sel_row['Paper_Vol']:.2f}%</div>
            </div>
            <div class="oq-kpi-card">
                <div class="oq-kpi-label">Max Drawdown</div>
                <div class="oq-kpi-val" style="color: #F43F5E;">{stats['max_dd']:.2f}%</div>
                <div class="oq-kpi-delta">Peak-to-Trough</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # CLEAN TEARSHEET SUB-TABS
    sub_perf, sub_risk, sub_lit = st.tabs([
        "Performance & Allocation Drift",
        "Drawdown & Proxy Breakdown",
        "Foundational Research & Related Literature",
    ])

    with sub_perf:
      with st.container(border=True):
        st.markdown(
            f"""
            <div class="oq-card-header">
                <div class="oq-card-title">Cumulative Performance vs. Beta-Equivalent Benchmark</div>
                <div class="oq-card-badge">{html.escape(', '.join(assets))} · {html.escape(badge)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(
            build_equity_chart(bt, sel_row["ID"], sel_row["Reb"], stats["beta"]),
            use_container_width=True,
            config={"displayModeBar": False},
        )

      with st.container(border=True):
        st.markdown(
            f"""
            <div class="oq-card-header">
                <div class="oq-card-title">Portfolio Weights & Intra-Period Drift (Unstacked Relative to 0%)</div>
                <div class="oq-card-badge">{html.escape(str(sel_row['Reb']))} Rebalancing · True Price Drift</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(
            build_weights_chart(w_df),
            use_container_width=True,
            config={"displayModeBar": False},
        )

    with sub_risk:
      with st.container(border=True):
        st.markdown(
            """
            <div class="oq-card-header">
                <div class="oq-card-title">Underwater Drawdown Profile</div>
                <div class="oq-card-badge">Strategy vs. Beta-Equivalent Benchmark</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.plotly_chart(
            build_drawdown_chart(bt, sel_row["ID"]),
            use_container_width=True,
            config={"displayModeBar": False},
        )

      latest_w = (w_df.iloc[-1] * 100.0).round(2).reset_index()
      latest_w.columns = ["Instrument", "Current Weight (%)"]
      latest_w["Historical Avg Weight (%)"] = (w_df.mean() * 100.0).round(2).values
      st.markdown('<div class="oq-section-label" style="margin-top: 14px;">Proxy Basket Allocation Summary</div>', unsafe_allow_html=True)
      st.dataframe(
          latest_w,
          use_container_width=True,
          hide_index=True,
          column_config={
              "Current Weight (%)": st.column_config.ProgressColumn(
                  "Latest Weight (%)", min_value=0, max_value=100, format="%.1f%%"
              ),
              "Historical Avg Weight (%)": st.column_config.NumberColumn(
                  "Historical Avg (%)", format="%.1f%%"
              ),
          },
      )

    with sub_lit:
      ac1, ac2 = st.columns([1.05, 1.25], gap="medium")
      with ac1:
        st.markdown(
            f"""
            <div class="oq-lit-card">
                <div class="oq-section-label" style="margin-top:0;">Foundational Source Study</div>
                <div class="oq-lit-title">{html.escape(str(sel_row['Paper']))}</div>
                <div class="oq-lit-meta">
                    <strong>Markets:</strong> {html.escape(str(sel_row['Markets']))}<br/>
                    <strong>Rebalancing:</strong> {html.escape(str(sel_row['Reb']))}<br/>
                    <strong>Factor Tags:</strong> {html.escape(str(sel_row['Keywords']))}
                </div>
                <div class="oq-btn-row">
                    <a class="oq-link-btn" href="{html.escape(str(sel_row['Paper_URL']))}" target="_blank">Read Source Study ↗</a>
                    <a class="oq-link-btn oq-link-btn-sec" href="{html.escape(str(sel_row['QP_URL']))}" target="_blank">Quantpedia Spec ↗</a>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
      with ac2:
        st.markdown('<div class="oq-section-label" style="margin-top:0;">Related Working Papers (Live arXiv q-fin Feed)</div>', unsafe_allow_html=True)
        rel_papers = fetch_related_papers(sel_row["Title"], sel_row["Keywords"])
        if rel_papers:
          for cp in rel_papers:
            with st.expander(f"{cp['title']}  ·  {cp['date']}"):
              st.caption(f"Authors: {cp['authors']}")
              st.write(cp["abstract"])
              st.markdown(
                  f'<div class="oq-btn-row">'
                  f'<a class="oq-link-btn" href="{html.escape(cp["url"])}" target="_blank">Abstract ↗</a>'
                  f'<a class="oq-link-btn oq-link-btn-sec" href="{html.escape(cp["pdf"])}" target="_blank">Download PDF ↗</a>'
                  f'</div>',
                  unsafe_allow_html=True,
              )
        else:
          st.caption("No matching arXiv working papers returned for this query.")

# ==============================================================================
# TAB 2: BULK STRATEGY IMPORTER
# ==============================================================================
with tab_import:
  with st.container(border=True):
    st.markdown(
        """
        <div class="oq-card-header">
            <div class="oq-card-title">Bulk Strategy Database Importer</div>
            <div class="oq-card-badge">Supports .txt & .html exports</div>
        </div>
        <div style="font-size: 13px; color: #94A3B8; padding: 4px 6px 10px 6px;">
            Upload a raw Quantpedia screener text export or saved HTML page to parse and update your strategy database.
        </div>
        """,
        unsafe_allow_html=True,
    )
    uploaded_file = st.file_uploader(
        "Drop .txt or .html export here",
        type=["txt", "html", "htm"],
        label_visibility="collapsed",
    )
    if uploaded_file is not None:
      raw_content = uploaded_file.read().decode("utf-8", errors="ignore")
      if uploaded_file.name.endswith(".txt"):
        new_rows = parse_quantpedia_raw_text(raw_content)
        new_df = pd.DataFrame(new_rows)
        new_df.to_csv(CSV_FILE, index=False)
        st.cache_data.clear()
        st.success(
            f"Parsed and saved {len(new_df):,} strategies into `{CSV_FILE}`. Switch back to the Strategy Screener tab."
        )
      else:
        matches = re.findall(
            r'#(0\d{3})</div>.*?href="(https://quantpedia\.com/strategies/[^"]+)">([^<]+)</a>',
            raw_content,
        )
        st.success(f"Found {len(matches)} strategy rows inside uploaded HTML.")
        for m_id, m_url, m_title in matches:
          st.write(f"**#{m_id}**: [{m_title}]({m_url})")
