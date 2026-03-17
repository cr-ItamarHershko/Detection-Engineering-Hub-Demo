"""
Detection Engineering Hub — Streamlit Frontend v3
Professional grey + purple enterprise release console for detection rule packages.
Talks to the FastAPI backend at http://localhost:9000

Design system: Light grey canvas, white panels, purple accent, enterprise-grade styling.
"""

import requests
import streamlit as st
from datetime import datetime

API = "http://localhost:9000"

# ---------------------------------------------------------------------------
# Design System CSS — Professional Grey + Purple
# ---------------------------------------------------------------------------

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

/* ===== Foundation — Professional Grey + Purple ===== */
:root {
    --bg-void: #F0F1F3;
    --bg-deepest: #E8E9EC;
    --bg-base: #EDEEF0;
    --bg-surface: #FFFFFF;
    --bg-elevated: #F7F7F8;
    --bg-card: #FFFFFF;
    --border-subtle: rgba(0,0,0,0.06);
    --border-default: rgba(0,0,0,0.10);
    --border-strong: rgba(0,0,0,0.18);
    --border-neon: rgba(124,58,237,0.25);
    --text-primary: #1A202C;
    --text-secondary: #3F4E63;
    --text-muted: #566578;
    --text-dim: #7B8BA2;
    --green-accent: #16A34A;
    --green-glow: rgba(22,163,74,0.10);
    --green-neon: none;
    --amber-accent: #D97706;
    --amber-glow: rgba(217,119,6,0.08);
    --amber-neon: none;
    --orange-accent: #EA580C;
    --orange-glow: rgba(234,88,12,0.08);
    --red-accent: #DC2626;
    --red-glow: rgba(220,38,38,0.08);
    --red-neon: none;
    --indigo-accent: #7C3AED;
    --indigo-glow: rgba(124,58,237,0.06);
    --cyan-accent: #7C3AED;
    --purple-accent: #7C3AED;
    --purple-soft: #8B5CF6;
    --purple-bg: rgba(124,58,237,0.06);
    --purple-border: rgba(124,58,237,0.20);
    --sprint-accent: #6366F1;
    --sprint-bg: rgba(99,102,241,0.07);
    --sprint-border: rgba(99,102,241,0.20);
    --radius-sharp: 6px;
    --radius-card: 8px;
    --radius-badge: 4px;
    --shadow-card: 0 1px 3px rgba(0,0,0,0.05), 0 1px 2px rgba(0,0,0,0.04);
    --shadow-elevated: 0 4px 14px rgba(0,0,0,0.08), 0 1px 4px rgba(0,0,0,0.05);
    --shadow-command: 0 2px 8px rgba(0,0,0,0.07), 0 1px 3px rgba(0,0,0,0.05);
}

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    -webkit-font-smoothing: antialiased;
}
h1, h2, h3, h4, h5, h6 {
    font-family: 'Inter', sans-serif;
    font-weight: 700;
    letter-spacing: -0.02em;
    color: var(--text-primary);
}
code, pre, .mono {
    font-family: 'JetBrains Mono', monospace;
}

/* ===== Page Shell — Clean light grey canvas ===== */
.stApp {
    background: var(--bg-void) !important;
}
[data-testid="stMain"] .block-container,
[data-testid="stMainBlockContainer"] {
    padding-top: 1.25rem !important;
    padding-bottom: 1rem !important;
    max-width: 1200px !important;
}

/* ===== Sidebar — Premium nav rail ===== */
section[data-testid="stSidebar"] {
    background: #FFFFFF !important;
    border-right: 1px solid var(--border-default) !important;
    box-shadow: 1px 0 8px rgba(0,0,0,0.03);
}
section[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.25rem;
    padding-left: 1rem;
    padding-right: 1rem;
}
section[data-testid="stSidebar"] .stButton > button {
    background: transparent;
    border: 1px solid transparent;
    color: var(--text-secondary);
    text-align: left;
    border-radius: var(--radius-sharp);
    transition: all 0.18s ease;
    font-weight: 500;
    font-size: 0.84rem;
    padding: 0.55rem 0.85rem;
    margin-bottom: 2px;
    letter-spacing: -0.005em;
}
section[data-testid="stSidebar"] .stButton > button:hover {
    background: rgba(124,58,237,0.05);
    border-color: rgba(124,58,237,0.12);
    color: var(--purple-accent);
    transform: translateX(1px);
}
/* Sidebar separator */
section[data-testid="stSidebar"] hr {
    border: none !important;
    border-top: 1px solid var(--border-subtle) !important;
    margin: 10px 0 6px !important;
}
/* Sign-out button — muted, smaller, at bottom */
section[data-testid="stSidebar"] .stButton:last-of-type > button {
    font-size: 0.76rem !important;
    color: var(--text-dim) !important;
    padding: 0.4rem 0.85rem !important;
    opacity: 0.8;
}
section[data-testid="stSidebar"] .stButton:last-of-type > button:hover {
    color: var(--red-accent) !important;
    background: rgba(220,38,38,0.05) !important;
    border-color: rgba(220,38,38,0.12) !important;
    opacity: 1;
}

/* ===== Page Header ===== */
.page-header {
    margin-bottom: 1.25rem;
    padding-bottom: 0.75rem;
    border-bottom: 1px solid var(--border-default);
}
.page-header h2 {
    font-size: 1.2rem;
    font-weight: 700;
    color: var(--text-primary);
    margin: 0;
    letter-spacing: -0.025em;
}
.page-header-sub {
    font-size: 0.68rem;
    color: var(--text-dim);
    margin-top: 3px;
    font-family: 'JetBrains Mono', monospace;
    letter-spacing: 0.03em;
}

/* ===== Badges — Enterprise status pills ===== */
.badge {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 3px 10px;
    border-radius: 5px;
    font-size: 0.65rem;
    font-weight: 600;
    letter-spacing: 0.04em;
    line-height: 1.5;
    vertical-align: middle;
    border: 1px solid transparent;
    text-transform: uppercase;
    font-family: 'JetBrains Mono', monospace;
}
.badge svg { width: 12px; height: 12px; flex-shrink: 0; }

.badge-published {
    background: rgba(22,163,74,0.10);
    color: #15803D;
    border-color: rgba(22,163,74,0.22);
}
.badge-pending {
    background: rgba(217,119,6,0.10);
    color: #92400E;
    border-color: rgba(217,119,6,0.22);
}
.badge-draft {
    background: rgba(100,116,139,0.10);
    color: #475569;
    border-color: rgba(100,116,139,0.20);
}
.badge-failed {
    background: rgba(220,38,38,0.10);
    color: #B91C1C;
    border-color: rgba(220,38,38,0.22);
}
.badge-hotfix {
    background: rgba(234,88,12,0.10);
    color: #9A3412;
    border-color: rgba(234,88,12,0.22);
}
.badge-sprint {
    background: var(--sprint-bg);
    color: #4338CA;
    border-color: var(--sprint-border);
}
.badge-role {
    background: var(--purple-bg);
    color: var(--purple-accent);
    border-color: var(--purple-border);
    font-size: 0.6rem;
    padding: 2px 8px;
}

/* ===== Metric Cards — Clean enterprise stats ===== */
.cyber-metric {
    background: var(--bg-surface);
    border: 1px solid var(--border-default);
    border-radius: var(--radius-card);
    padding: 20px 22px;
    transition: all 0.2s ease;
    position: relative;
    overflow: hidden;
    box-shadow: var(--shadow-card);
}
.cyber-metric::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: var(--metric-color, var(--border-default));
    border-radius: var(--radius-card) var(--radius-card) 0 0;
}
.cyber-metric:hover {
    border-color: var(--border-strong);
    box-shadow: var(--shadow-elevated);
}
.cyber-metric-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 2rem;
    font-weight: 700;
    color: var(--text-primary);
    letter-spacing: -0.03em;
    line-height: 1.1;
    margin-bottom: 6px;
}
.cyber-metric-label {
    font-size: 0.72rem;
    font-weight: 600;
    color: var(--text-secondary);
    display: flex;
    align-items: center;
    gap: 6px;
}
.cyber-metric-dot {
    width: 7px; height: 7px;
    border-radius: 50%;
    display: inline-block;
    flex-shrink: 0;
}
.dot-green  { background: var(--green-accent); }
.dot-amber  { background: var(--amber-accent); }
.dot-red    { background: var(--red-accent); }
.dot-indigo { background: var(--indigo-accent); }
.dot-orange { background: var(--orange-accent); }

/* Fallback for st.metric (used in detail pages) */
[data-testid="stMetric"] {
    background: var(--bg-surface);
    border: 1px solid var(--border-default);
    border-radius: var(--radius-card);
    padding: 16px 18px;
    transition: border-color 0.2s ease;
}
[data-testid="stMetric"]:hover {
    border-color: var(--border-strong);
    box-shadow: var(--shadow-card);
}
[data-testid="stMetricLabel"] {
    color: var(--text-muted) !important;
    font-size: 0.68rem !important;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    font-weight: 600;
}
[data-testid="stMetricValue"] {
    font-family: 'JetBrains Mono', monospace !important;
    font-weight: 700 !important;
    font-size: 1.4rem !important;
    letter-spacing: -0.02em;
}

/* ===== Section Label ===== */
.sec {
    font-size: 0.63rem;
    font-weight: 700;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.12em;
    margin: 16px 0 10px;
    padding-bottom: 6px;
    border-bottom: 1px solid var(--border-subtle);
    display: flex;
    align-items: center;
    gap: 8px;
    font-family: 'JetBrains Mono', monospace;
}
.sec:first-child { margin-top: 4px; }
.sec::before {
    content: '';
    width: 3px;
    height: 12px;
    background: var(--purple-accent);
    border-radius: 2px;
    opacity: 0.7;
}

/* ===== Cards — Clean solid panels ===== */
.card {
    background: var(--bg-surface);
    border: 1px solid var(--border-default);
    border-radius: 10px;
    padding: 12px 16px;
    margin-bottom: 5px;
    transition: all 0.15s ease;
    cursor: default;
    box-shadow: var(--shadow-card);
}
.card:hover {
    border-color: var(--border-strong);
    box-shadow: var(--shadow-elevated);
}
.card-accent-pending { border-left: 3px solid var(--amber-accent); }
.card-accent-published { border-left: 3px solid var(--green-accent); }
.card-accent-hotfix { border-left: 3px solid var(--orange-accent); }
.card-accent-failed { border-left: 3px solid var(--red-accent); }

/* ===== Stepper — Clean connected steps ===== */
.stepper {
    display: flex;
    align-items: center;
    gap: 0;
    margin: 8px 0 18px;
    padding: 12px 20px;
    background: var(--bg-surface);
    border-radius: 10px;
    border: 1px solid var(--border-default);
    box-shadow: var(--shadow-card);
}
.step {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 0.78rem;
    font-weight: 500;
    white-space: nowrap;
    font-family: 'JetBrains Mono', monospace;
}
.step-done     { color: var(--green-accent); }
.step-active   { color: var(--purple-accent); font-weight: 700; }
.step-upcoming { color: var(--text-dim); }
.step-sep {
    flex: 1;
    height: 2px;
    margin: 0 12px;
    min-width: 20px;
    position: relative;
}
.step-sep::before {
    content: '';
    position: absolute;
    right: -6px; top: 50%;
    transform: translateY(-50%);
    border: 4px solid transparent;
    border-left: 5px solid;
    border-left-color: inherit;
}
.step-sep-done     { background: var(--green-accent); opacity: 0.5; }
.step-sep-done::before { border-left-color: rgba(22,163,74,0.5); }
.step-sep-active   { background: linear-gradient(90deg, var(--green-accent) 0%, var(--text-dim) 100%); opacity: 0.4; }
.step-sep-active::before { border-left-color: rgba(100,116,139,0.4); }
.step-sep-upcoming { background: var(--text-dim); opacity: 0.15; }
.step-sep-upcoming::before { border-left-color: rgba(148,163,184,0.15); }
.step-icon {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 26px; height: 26px;
    border-radius: 50%;
    flex-shrink: 0;
    font-size: 0.65rem;
    font-weight: 700;
    font-family: 'JetBrains Mono', monospace;
}
.step-icon-done {
    background: rgba(22,163,74,0.1);
    color: var(--green-accent);
    border: 2px solid rgba(22,163,74,0.3);
}
.step-icon-active {
    background: var(--purple-bg);
    color: var(--purple-accent);
    border: 2px solid var(--purple-border);
}
.step-icon-upcoming {
    background: var(--bg-elevated);
    color: var(--text-dim);
    border: 1.5px solid var(--border-default);
}

/* ===== Rule Items ===== */
.rule-item {
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sharp);
    padding: 10px 16px;
    margin-bottom: 4px;
    display: flex;
    align-items: center;
    gap: 10px;
    transition: border-color 0.15s ease;
}
.rule-item:hover { border-color: var(--border-default); }
.rule-name { font-weight: 600; color: var(--text-primary); font-size: 0.85rem; }
.rule-fmt {
    background: var(--purple-bg);
    color: var(--purple-accent);
    padding: 2px 8px;
    border-radius: 4px;
    font-size: 0.65rem;
    font-weight: 600;
    font-family: 'JetBrains Mono', monospace;
    border: 1px solid var(--purple-border);
}
.change-added    { color: var(--green-accent); font-weight: 700; min-width: 14px; text-align: center; }
.change-modified { color: var(--amber-accent); font-weight: 700; min-width: 14px; text-align: center; }
.change-removed  { color: var(--red-accent); font-weight: 700; min-width: 14px; text-align: center; }
.change-none     { color: var(--text-dim); min-width: 14px; text-align: center; }

/* ===== Diff Chips ===== */
.diff-summary {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    margin: 8px 0 16px;
}
.diff-chip {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 5px 14px;
    border-radius: var(--radius-sharp);
    font-size: 0.75rem;
    font-weight: 600;
    border: 1px solid transparent;
    font-family: 'JetBrains Mono', monospace;
}
.diff-added    { background: rgba(22,163,74,0.07); color: var(--green-accent); border-color: rgba(22,163,74,0.18); }
.diff-modified { background: rgba(217,119,6,0.07); color: var(--amber-accent); border-color: rgba(217,119,6,0.18); }
.diff-removed  { background: rgba(220,38,38,0.07); color: var(--red-accent); border-color: rgba(220,38,38,0.18); }
.diff-unchanged { background: rgba(100,116,139,0.05); color: var(--text-dim); border-color: rgba(100,116,139,0.1); }

/* ===== Trust Boundary Banner ===== */
.trust-banner {
    background: rgba(217,119,6,0.04);
    border: 1px solid rgba(217,119,6,0.15);
    border-left: 3px solid var(--amber-accent);
    border-radius: 10px;
    padding: 12px 16px;
    color: #78350F;
    font-size: 0.78rem;
    font-weight: 500;
    margin: 8px 0 16px;
    line-height: 1.6;
    display: flex;
    align-items: flex-start;
    gap: 10px;
}
.trust-banner b { color: #B45309; }
.trust-icon { flex-shrink: 0; width: 18px; height: 18px; margin-top: 1px; }

/* ===== Code/Command Panel — Professional code block ===== */
.cmd-panel {
    background: var(--bg-surface);
    border: 1px solid var(--border-default);
    border-radius: 10px;
    overflow: hidden;
    margin: 10px 0 18px;
    box-shadow: var(--shadow-card);
}
.cmd-panel-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 9px 16px;
    border-bottom: 1px solid var(--border-subtle);
    background: #F7F8FA;
}
.cmd-panel-label {
    font-size: 0.66rem;
    font-weight: 600;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.08em;
    display: flex;
    align-items: center;
    gap: 6px;
    font-family: 'JetBrains Mono', monospace;
}
.cmd-panel-lang {
    background: rgba(124,58,237,0.06);
    color: var(--purple-accent);
    padding: 2px 9px;
    border-radius: 5px;
    font-size: 0.6rem;
    font-weight: 600;
    font-family: 'JetBrains Mono', monospace;
    border: 1px solid rgba(124,58,237,0.12);
}
.cmd-panel-body {
    padding: 14px 16px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    line-height: 1.7;
    color: var(--text-primary);
    white-space: pre-wrap;
    word-break: break-all;
    background: #FAFBFC;
}

/* ===== Success / Confirm Banners ===== */
.success-banner {
    background: rgba(34,197,94,0.03);
    border: 1px solid rgba(34,197,94,0.15);
    border-left: 3px solid var(--green-accent);
    border-radius: 10px;
    padding: 12px 16px;
    margin-bottom: 14px;
    display: flex;
    align-items: flex-start;
    gap: 10px;
}
.success-banner { color: var(--text-primary); }
.success-banner b { color: var(--green-accent); }
.confirm-card {
    background: rgba(22,163,74,0.03);
    border: 1px solid rgba(22,163,74,0.12);
    border-radius: var(--radius-card);
    padding: 16px 20px;
    color: var(--text-primary);
}

/* ===== Needs Attention ===== */
.attention-card {
    background: rgba(234,179,8,0.02);
    border: 1px solid rgba(234,179,8,0.10);
    border-left: 2px solid var(--amber-accent);
    border-radius: var(--radius-card);
    padding: 14px 18px;
    margin-bottom: 6px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    transition: all 0.15s ease;
}
.attention-card:hover {
    background: rgba(217,119,6,0.04);
}

/* ===== Audit Row ===== */
.audit-row {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 8px 0;
    border-bottom: 1px solid var(--border-subtle);
    font-size: 0.78rem;
}
.audit-tag {
    background: var(--purple-bg);
    color: var(--purple-accent);
    padding: 3px 10px;
    border-radius: 4px;
    font-size: 0.65rem;
    font-weight: 600;
    white-space: nowrap;
    font-family: 'JetBrains Mono', monospace;
    border: 1px solid var(--purple-border);
}
.audit-who  { color: var(--text-primary); font-weight: 500; }
.audit-what { color: var(--text-secondary); }
.audit-when { color: var(--text-dim); font-size: 0.7rem; margin-left: auto; white-space: nowrap; font-family: 'JetBrains Mono', monospace; }

/* ===== Compare Console ===== */
.cmp-header {
    background: var(--bg-surface);
    border: 1px solid var(--border-default);
    border-radius: 10px;
    padding: 18px 22px;
    position: relative;
    overflow: hidden;
    box-shadow: var(--shadow-card);
}
.cmp-header::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    border-radius: var(--radius-card) var(--radius-card) 0 0;
}
.cmp-header.cmp-baseline::before { background: var(--purple-accent); }
.cmp-header.cmp-target::before { background: var(--green-accent); }
.cmp-label {
    font-size: 0.62rem;
    font-weight: 700;
    font-family: 'JetBrains Mono', monospace;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    margin-bottom: 8px;
}
.cmp-baseline .cmp-label { color: var(--purple-accent); }
.cmp-target .cmp-label { color: var(--green-accent); }
.cmp-version {
    font-size: 1.35rem;
    font-weight: 700;
    color: var(--text-primary);
    letter-spacing: -0.03em;
    font-family: 'JetBrains Mono', monospace;
}
.cmp-meta {
    font-size: 0.75rem;
    color: var(--text-secondary);
    margin-top: 8px;
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    align-items: center;
}
.cmp-meta-item {
    display: inline-flex;
    align-items: center;
    gap: 4px;
}
.cmp-arrow {
    display: flex;
    align-items: center;
    justify-content: center;
    color: var(--purple-accent);
    font-size: 1.4rem;
    padding: 0 4px;
    opacity: 0.7;
    font-family: 'JetBrains Mono', monospace;
}
.cmp-summary-bar {
    background: var(--bg-surface);
    border: 1px solid var(--border-default);
    border-radius: var(--radius-card);
    padding: 14px 20px;
    font-size: 0.78rem;
    font-family: 'JetBrains Mono', monospace;
    color: var(--text-secondary);
    margin-bottom: 16px;
    display: flex;
    align-items: center;
    gap: 6px;
}
.cmp-summary-bar .sum-icon {
    color: var(--purple-accent);
    font-size: 0.7rem;
    opacity: 0.7;
}
/* Diff section panels */
.diff-section {
    background: var(--bg-surface);
    border: 1px solid var(--border-default);
    border-radius: 10px;
    margin-bottom: 12px;
    overflow: hidden;
    box-shadow: var(--shadow-card);
}
.diff-section-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 20px;
    border-bottom: 1px solid var(--border-subtle);
}
.diff-section-title {
    font-size: 0.78rem;
    font-weight: 700;
    font-family: 'JetBrains Mono', monospace;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    display: flex;
    align-items: center;
    gap: 8px;
}
.diff-section.section-added .diff-section-title { color: var(--green-accent); }
.diff-section.section-modified .diff-section-title { color: var(--amber-accent); }
.diff-section.section-removed .diff-section-title { color: var(--red-accent); }
.diff-section-count {
    font-size: 0.7rem;
    font-family: 'JetBrains Mono', monospace;
    padding: 2px 10px;
    border-radius: var(--radius-sharp);
    font-weight: 600;
}
.section-added .diff-section-count {
    background: rgba(22,163,74,0.08);
    color: var(--green-accent);
    border: 1px solid rgba(22,163,74,0.18);
}
.section-modified .diff-section-count {
    background: rgba(217,119,6,0.08);
    color: var(--amber-accent);
    border: 1px solid rgba(217,119,6,0.18);
}
.section-removed .diff-section-count {
    background: rgba(220,38,38,0.08);
    color: var(--red-accent);
    border: 1px solid rgba(220,38,38,0.18);
}
.diff-section-body { padding: 4px 8px; }
.diff-rule {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 8px 12px;
    border-radius: var(--radius-sharp);
    transition: background 0.12s ease;
}
.diff-rule:hover { background: var(--bg-elevated); }
.diff-rule-indicator {
    width: 22px;
    height: 22px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: var(--radius-sharp);
    font-size: 0.72rem;
    font-weight: 800;
    font-family: 'JetBrains Mono', monospace;
    flex-shrink: 0;
}
.diff-rule.rule-added .diff-rule-indicator {
    background: rgba(22,163,74,0.08);
    color: var(--green-accent);
    border: 1px solid rgba(22,163,74,0.2);
}
.diff-rule.rule-modified .diff-rule-indicator {
    background: rgba(217,119,6,0.08);
    color: var(--amber-accent);
    border: 1px solid rgba(217,119,6,0.2);
}
.diff-rule.rule-removed .diff-rule-indicator {
    background: rgba(220,38,38,0.08);
    color: var(--red-accent);
    border: 1px solid rgba(220,38,38,0.2);
}
.diff-rule-name {
    font-weight: 600;
    color: var(--text-primary);
    font-size: 0.82rem;
    flex: 1;
    min-width: 0;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}
.diff-rule-detail {
    font-size: 0.68rem;
    font-family: 'JetBrains Mono', monospace;
    color: var(--text-dim);
    flex-shrink: 0;
}
.diff-rule-hash {
    font-size: 0.62rem;
    font-family: 'JetBrains Mono', monospace;
    color: var(--text-dim);
    opacity: 0.6;
}
/* Diff stat chips */
.diff-stats {
    display: flex;
    gap: 6px;
    align-items: center;
}
.diff-stat-chip {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 6px 16px;
    border-radius: var(--radius-sharp);
    font-size: 0.78rem;
    font-weight: 700;
    font-family: 'JetBrains Mono', monospace;
}
.diff-stat-chip.stat-added {
    background: rgba(22,163,74,0.07);
    color: var(--green-accent);
    border: 1px solid rgba(22,163,74,0.18);
}
.diff-stat-chip.stat-modified {
    background: rgba(217,119,6,0.07);
    color: var(--amber-accent);
    border: 1px solid rgba(217,119,6,0.18);
}
.diff-stat-chip.stat-removed {
    background: rgba(220,38,38,0.07);
    color: var(--red-accent);
    border: 1px solid rgba(220,38,38,0.18);
}

/* ===== Empty State ===== */
.empty-state {
    text-align: center;
    padding: 40px 24px;
    color: var(--text-dim);
}
.empty-state-title {
    font-size: 0.9rem;
    font-weight: 600;
    color: var(--text-muted);
    margin-bottom: 6px;
    font-family: 'JetBrains Mono', monospace;
}
.empty-state-sub { font-size: 0.8rem; color: var(--text-dim); }

/* ===== Login Page ===== */
.login-shell {
    background: var(--bg-surface);
    border: 1px solid var(--border-default);
    border-radius: var(--radius-card);
    padding: 32px;
    max-width: 400px;
    margin: 0 auto;
    position: relative;
    overflow: hidden;
    box-shadow: var(--shadow-elevated);
}
.login-shell::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: var(--purple-accent);
    border-radius: var(--radius-card) var(--radius-card) 0 0;
}
.login-brand {
    text-align: center;
    margin-bottom: 24px;
}
.login-brand h3 {
    font-size: 1.15rem;
    font-weight: 700;
    color: var(--text-primary);
    margin: 0;
    letter-spacing: -0.02em;
}
.login-brand-sub {
    font-size: 0.75rem;
    color: var(--text-dim);
    margin-top: 4px;
    font-family: 'JetBrains Mono', monospace;
}
.login-shield {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 48px; height: 48px;
    border-radius: var(--radius-card);
    background: var(--purple-bg);
    border: 1px solid var(--purple-border);
    margin-bottom: 12px;
}

/* ===== Detail Header ===== */
.detail-header {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 4px;
}
.detail-version {
    font-size: 1.4rem;
    font-weight: 700;
    color: var(--text-primary);
    letter-spacing: -0.03em;
    font-family: 'JetBrains Mono', monospace;
}

/* ===== Sidebar Branding ===== */
.sidebar-brand {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 2px 0 14px;
    margin-bottom: 8px;
    border-bottom: 1px solid var(--border-subtle);
}
.sidebar-logo {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 38px; height: 38px;
    border-radius: 10px;
    background: linear-gradient(135deg, rgba(124,58,237,0.1) 0%, rgba(99,102,241,0.08) 100%);
    border: 1px solid rgba(124,58,237,0.18);
    flex-shrink: 0;
}
.sidebar-logo svg { width: 20px; height: 20px; }
.sidebar-brand-name {
    font-size: 0.88rem;
    font-weight: 700;
    color: var(--text-primary);
    letter-spacing: -0.015em;
    line-height: 1.25;
}
.sidebar-brand-sub {
    font-size: 0.6rem;
    color: var(--text-dim);
    font-family: 'JetBrains Mono', monospace;
    letter-spacing: 0.03em;
    margin-top: 1px;
}

/* ===== User pill ===== */
.user-pill {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 8px 11px;
    background: var(--bg-elevated);
    border: 1px solid var(--border-subtle);
    border-radius: 8px;
    margin-bottom: 12px;
    transition: border-color 0.15s ease;
}
.user-pill:hover { border-color: var(--border-default); }
.user-avatar {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 28px; height: 28px;
    border-radius: 7px;
    background: linear-gradient(135deg, var(--purple-accent) 0%, #8B5CF6 100%);
    color: #FFFFFF;
    font-weight: 700;
    font-size: 0.68rem;
    flex-shrink: 0;
    font-family: 'JetBrains Mono', monospace;
    letter-spacing: 0.02em;
}
.user-name { font-weight: 600; font-size: 0.8rem; color: var(--text-primary); line-height: 1.2; }
.user-role-inline { margin-top: 1px; }

/* ===== Nav active indicator ===== */
.nav-active {
    background: var(--purple-accent) !important;
    border-color: var(--purple-accent) !important;
    color: #FFFFFF !important;
    font-weight: 600 !important;
    border-radius: var(--radius-sharp) !important;
    box-shadow: 0 2px 6px rgba(124,58,237,0.22) !important;
    letter-spacing: -0.005em;
    font-size: 0.82rem;
}

/* ===== Tabs ===== */
.stTabs [data-baseweb="tab-list"] {
    gap: 0;
    border-bottom: 1px solid var(--border-default);
    background: transparent;
}
.stTabs [data-baseweb="tab"] {
    font-size: 0.78rem;
    font-weight: 500;
    padding: 10px 22px;
    color: var(--text-dim);
    font-family: 'Inter', sans-serif;
    letter-spacing: -0.005em;
    transition: color 0.15s ease;
}
.stTabs [data-baseweb="tab"]:hover {
    color: var(--text-secondary) !important;
}
.stTabs [aria-selected="true"] {
    color: var(--purple-accent) !important;
    font-weight: 600;
}
.stTabs [data-baseweb="tab-highlight"] {
    background-color: var(--purple-accent) !important;
    height: 2px !important;
}

/* ===== Selectbox / Input upgrades ===== */
[data-testid="stSelectbox"] > div > div {
    background: var(--bg-surface) !important;
    border-color: var(--border-default) !important;
    border-radius: 8px !important;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
}
[data-testid="stSelectbox"] > div > div:hover {
    border-color: var(--border-strong) !important;
}
[data-testid="stTextInput"] > div > div > input {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
    border-color: var(--border-default) !important;
    border-radius: 8px !important;
    color: var(--text-primary) !important;
    -webkit-text-fill-color: var(--text-primary) !important;
    font-family: 'JetBrains Mono', monospace;
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
}
[data-testid="stTextInput"] > div > div > input:hover {
    border-color: var(--border-strong) !important;
}
[data-testid="stTextInput"] > div > div > input:focus {
    border-color: var(--purple-accent) !important;
    box-shadow: 0 0 0 3px rgba(124,58,237,0.08) !important;
}
/* Force white background on the baseweb wrapper div that wraps every input */
[data-testid="stTextInput"] div[data-baseweb="base-input"],
[data-testid="stTextInput"] div[data-baseweb="input"] {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
}
[data-testid="stTextInput"] div[data-baseweb="base-input"] > input,
[data-testid="stTextInput"] div[data-baseweb="input"] > input,
[data-testid="stTextInput"] input {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
    color: var(--text-primary) !important;
    -webkit-text-fill-color: var(--text-primary) !important;
}

/* ===== Buttons — Purple primary ===== */
.stButton > button[kind="primary"],
button[data-testid="stFormSubmitButton"],
[data-testid="stFormSubmitButton"] > button {
    border-radius: 8px !important;
}
button[data-testid="baseButton-primary"],
[data-testid="stFormSubmitButton"] > button,
.stButton > button[kind="primary"] {
    background: var(--purple-accent) !important;
    border: 1px solid var(--purple-accent) !important;
    color: #FFFFFF !important;
    font-family: 'Inter', sans-serif;
    font-weight: 600;
    font-size: 0.85rem;
    letter-spacing: -0.005em;
    transition: all 0.18s ease;
    box-shadow: 0 1px 3px rgba(124,58,237,0.2);
}
button[data-testid="baseButton-primary"]:hover,
[data-testid="stFormSubmitButton"] > button:hover,
.stButton > button[kind="primary"]:hover {
    background: #6D28D9 !important;
    border-color: #6D28D9 !important;
    box-shadow: 0 4px 12px rgba(124,58,237,0.3) !important;
    transform: translateY(-0.5px);
}

/* ===== Input text color — ensure visibility on light bg ===== */
[data-testid="stTextInput"] input,
[data-testid="stTextInput"] > div > div > input,
[data-testid="stNumberInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stSelectbox"] input,
[data-testid="stMultiSelect"] input {
    color: var(--text-primary) !important;
    -webkit-text-fill-color: var(--text-primary) !important;
}
/* Password field */
input[type="password"] {
    color: var(--text-primary) !important;
    -webkit-text-fill-color: var(--text-primary) !important;
}
/* Password reveal eye button */
[data-baseweb="input"] [data-testid="InputPasswordHide"],
[data-baseweb="input"] [data-testid="InputPasswordShow"],
[data-baseweb="base-input"] button[aria-label*="assword"],
div[data-baseweb="input"] button,
div[data-baseweb="base-input"] button {
    color: #1a1a2e !important;
    background: transparent !important;
    opacity: 1 !important;
}
[data-baseweb="input"] button svg,
[data-baseweb="base-input"] button svg,
div[data-baseweb="input"] button svg path,
div[data-baseweb="base-input"] button svg path {
    fill: #1a1a2e !important;
    stroke: #1a1a2e !important;
    opacity: 1 !important;
}
/* Placeholder text */
[data-testid="stTextInput"] input::placeholder,
input[type="password"]::placeholder,
[data-testid="stTextArea"] textarea::placeholder {
    color: var(--text-dim) !important;
    -webkit-text-fill-color: var(--text-dim) !important;
    opacity: 1 !important;
}

/* ===== Metadata Grid (Nano Banana ref) ===== */
.meta-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0;
    background: var(--bg-surface);
    border: 1px solid var(--border-default);
    border-radius: 10px;
    overflow: hidden;
    box-shadow: var(--shadow-card);
}
.meta-row {
    display: flex;
    justify-content: space-between;
    padding: 10px 16px;
    border-bottom: 1px solid var(--border-subtle);
    transition: background 0.1s ease;
}
.meta-row:hover { background: var(--bg-elevated); }
.meta-row:last-child { border-bottom: none; }
.meta-key {
    font-size: 0.78rem;
    color: var(--text-muted);
}
.meta-val {
    font-size: 0.78rem;
    color: var(--text-primary);
    font-weight: 600;
    font-family: 'JetBrains Mono', monospace;
}

/* ===== Approval Chain (Nano Banana ref) ===== */
.approval-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 12px 16px;
    background: var(--bg-surface);
    border: 1px solid var(--border-default);
    border-radius: var(--radius-card);
    margin-bottom: 6px;
}
.approval-label {
    font-size: 0.82rem;
    color: var(--text-primary);
    font-weight: 500;
}
.approval-status {
    font-size: 0.75rem;
    font-weight: 600;
    font-family: 'JetBrains Mono', monospace;
}

/* ===== Data Table (Nano Banana ref) ===== */
.data-table {
    width: 100%;
    border-collapse: separate;
    border-spacing: 0;
    background: var(--bg-surface);
    border: 1px solid var(--border-default);
    border-radius: var(--radius-card);
    overflow: hidden;
}
.data-table thead th {
    padding: 11px 16px;
    font-size: 0.66rem;
    font-weight: 800;
    color: var(--text-secondary);
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-family: 'JetBrains Mono', monospace;
    text-align: left;
    border-bottom: 2px solid var(--border-default);
    background: #F4F5F7;
}
.data-table tbody tr {
    transition: background 0.1s ease;
}
.data-table tbody tr:hover {
    background: var(--bg-elevated);
}
.data-table tbody td {
    padding: 10px 16px;
    font-size: 0.82rem;
    color: var(--text-primary);
    border-bottom: 1px solid var(--border-subtle);
}
.data-table tbody tr:last-child td {
    border-bottom: none;
}
.progress-bar-bg {
    width: 80px;
    height: 4px;
    background: rgba(148,163,184,0.08);
    border-radius: 2px;
    overflow: hidden;
    display: inline-block;
    vertical-align: middle;
}
.progress-bar-fill {
    height: 100%;
    border-radius: 2px;
    background: var(--purple-accent);
}

/* ===== Hide Streamlit chrome ===== */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header { visibility: hidden; }

/* ===== Scrollbar — Subtle grey ===== */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(0,0,0,0.12); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: rgba(0,0,0,0.2); }

/* ===== Metric Cards v2 — Clean accent bar ===== */
.cyber-metric {
    background: var(--bg-surface);
    border: 1px solid var(--border-default);
    border-radius: 10px;
    padding: 16px 18px 13px;
    transition: all 0.2s ease;
    position: relative;
    overflow: hidden;
    box-shadow: var(--shadow-card);
}
.cyber-metric::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2.5px;
    background: var(--metric-color, var(--border-default));
    border-radius: 10px 10px 0 0;
}
.cyber-metric::after {
    display: none;
}

/* ===== Dashboard Release Table ===== */
.release-table-row {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 10px 16px;
    background: var(--bg-surface);
    border: 1px solid var(--border-default);
    border-radius: var(--radius-card);
    margin-bottom: 5px;
    transition: all 0.18s ease;
    cursor: pointer;
    box-shadow: 0 1px 2px rgba(0,0,0,0.03);
}
.release-table-row:hover {
    border-color: var(--purple-border);
    background: rgba(124,58,237,0.025);
    box-shadow: var(--shadow-card);
}
.release-table-header {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 7px 16px;
    font-size: 0.6rem;
    font-weight: 700;
    color: var(--text-dim);
    text-transform: uppercase;
    letter-spacing: 0.1em;
    font-family: 'JetBrains Mono', monospace;
    border-bottom: 1px solid var(--border-subtle);
    margin-bottom: 4px;
}

/* ===== Admin Config Panels ===== */
.config-section {
    background: var(--bg-surface);
    border: 1px solid var(--border-default);
    border-radius: 10px;
    overflow: hidden;
    margin-bottom: 14px;
    box-shadow: var(--shadow-card);
}
.config-section-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 11px 18px;
    background: #F7F8FA;
    border-bottom: 1px solid var(--border-subtle);
}
.config-section-title {
    font-size: 0.78rem;
    font-weight: 700;
    color: var(--text-primary);
    display: flex;
    align-items: center;
    gap: 8px;
}
.config-section-count {
    font-size: 0.62rem;
    color: var(--text-muted);
    font-family: 'JetBrains Mono', monospace;
    background: var(--bg-elevated);
    padding: 3px 10px;
    border-radius: 6px;
    border: 1px solid var(--border-subtle);
    font-weight: 500;
}
.config-item {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 11px 18px;
    border-bottom: 1px solid var(--border-subtle);
    transition: all 0.15s ease;
}
.config-item:last-child { border-bottom: none; }
.config-item:hover { background: rgba(124,58,237,0.02); }
.config-icon {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 34px; height: 34px;
    border-radius: 8px;
    flex-shrink: 0;
    font-size: 0.72rem;
}
.config-icon-engine {
    background: rgba(22,163,74,0.08);
    color: var(--green-accent);
    border: 1px solid rgba(22,163,74,0.15);
}
.config-icon-repo {
    background: var(--purple-bg);
    color: var(--purple-accent);
    border: 1px solid var(--purple-border);
}
.config-name {
    font-weight: 600;
    font-size: 0.88rem;
    color: var(--text-primary);
}
.config-desc {
    font-size: 0.78rem;
    color: var(--text-muted);
    margin-top: 2px;
}
.config-tags { display: flex; gap: 4px; margin-left: auto; flex-wrap: wrap; }

/* ===== Attention Card v2 ===== */
.attention-card-v2 {
    background: var(--bg-surface);
    border: 1px solid rgba(234,179,8,0.15);
    border-left: 3px solid var(--amber-accent);
    border-radius: var(--radius-card);
    padding: 14px 18px;
    margin-bottom: 8px;
    transition: all 0.15s ease;
    box-shadow: var(--shadow-card);
}
.attention-card-v2:hover {
    background: rgba(217,119,6,0.03);
    border-color: rgba(217,119,6,0.2);
}
.attention-card-v2-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 6px;
}
.attention-card-v2-meta {
    display: flex;
    align-items: center;
    gap: 8px;
    font-size: 0.75rem;
    color: var(--text-muted);
}

/* ===== Activity Strip v2 ===== */
.activity-item-v2 {
    display: flex;
    align-items: flex-start;
    gap: 10px;
    padding: 9px 12px;
    background: var(--bg-surface);
    border: 1px solid var(--border-default);
    border-radius: var(--radius-card);
    margin-bottom: 4px;
    font-size: 0.78rem;
    transition: all 0.12s ease;
    position: relative;
    box-shadow: 0 1px 2px rgba(0,0,0,0.02);
}
.activity-item-v2:hover {
    background: var(--bg-elevated);
    border-color: var(--border-strong);
}
.activity-icon-wrap {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 24px; height: 24px;
    border-radius: 50%;
    flex-shrink: 0;
    margin-top: 1px;
}
.activity-icon-green { background: rgba(34,197,94,0.1); color: var(--green-accent); }
.activity-icon-amber { background: rgba(234,179,8,0.1); color: var(--amber-accent); }
.activity-icon-indigo { background: rgba(99,102,241,0.1); color: var(--indigo-accent); }

/* ===== Command Panel v2 — Operationally important code block ===== */
.cmd-panel-v2 {
    background: #F1F2F5;
    border: 1px solid var(--border-strong);
    border-radius: var(--radius-card);
    overflow: hidden;
    margin: 8px 0 14px;
    box-shadow: var(--shadow-command);
}
.cmd-panel-v2-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 18px;
    background: #E8EAF0;
    border-bottom: 1px solid var(--border-default);
}
.cmd-panel-v2-dots {
    display: flex;
    gap: 5px;
}
.cmd-panel-v2-dots span {
    width: 8px; height: 8px;
    border-radius: 50%;
}
.cmd-panel-v2-label {
    font-size: 0.66rem;
    font-weight: 700;
    color: var(--text-secondary);
    text-transform: uppercase;
    letter-spacing: 0.08em;
    display: flex;
    align-items: center;
    gap: 8px;
    font-family: 'JetBrains Mono', monospace;
}
.cmd-panel-v2-body {
    padding: 14px 18px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    line-height: 1.7;
    color: var(--text-primary);
    white-space: pre-wrap;
    word-break: break-all;
}

/* ===== Copy Button v2 ===== */
.copy-btn-v2 {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 5px 14px;
    background: #FFFFFF;
    border: 1px solid var(--border-default);
    border-radius: var(--radius-sharp);
    color: var(--text-muted);
    font-size: 0.68rem;
    font-weight: 600;
    font-family: 'JetBrains Mono', monospace;
    cursor: pointer;
    transition: all 0.15s ease;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    box-shadow: var(--shadow-card);
}
.copy-btn-v2:hover {
    background: var(--purple-bg);
    border-color: var(--purple-border);
    color: var(--purple-accent);
}
.copy-btn-v2.copied {
    background: var(--purple-bg);
    border-color: var(--purple-border);
    color: var(--purple-accent);
}

/* ===== Workflow Step Panel v2 — Stronger visual separation ===== */
.wf-step-v2 {
    display: flex;
    gap: 14px;
    padding: 16px 18px;
    background: var(--bg-surface);
    border: 1px solid var(--border-default);
    border-radius: var(--radius-card);
    margin-bottom: 6px;
    transition: all 0.15s ease;
    position: relative;
    box-shadow: var(--shadow-card);
}
.wf-step-v2-done {
    border-left: 3px solid var(--green-accent);
    background: rgba(22,163,74,0.025);
}
.wf-step-v2-active {
    border-left: 3px solid var(--purple-accent);
    background: rgba(124,58,237,0.03);
    box-shadow: var(--shadow-elevated);
}
.wf-step-v2-upcoming {
    border-left: 3px solid var(--border-subtle);
    opacity: 0.55;
}
.wf-connector {
    position: absolute;
    left: 31px;
    bottom: -8px;
    width: 2px;
    height: 8px;
    z-index: 2;
}
.wf-connector-done { background: rgba(22,163,74,0.25); }
.wf-connector-active { background: rgba(124,58,237,0.25); }

/* ===== Git Step v2 ===== */
.git-step-v2 {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    padding: 12px 0;
    border-bottom: 1px solid var(--border-subtle);
}
.git-step-v2:last-child { border-bottom: none; padding-bottom: 4px; }
.git-step-v2-num {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 22px; height: 22px;
    border-radius: 50%;
    background: var(--purple-bg);
    border: 1px solid var(--purple-border);
    font-size: 0.6rem;
    color: var(--purple-accent);
    font-family: 'JetBrains Mono', monospace;
    font-weight: 700;
    flex-shrink: 0;
    margin-top: 1px;
}
.git-step-v2-cmd {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.8rem;
    color: var(--text-primary);
    flex: 1;
    word-break: break-all;
}
.git-step-v2-comment {
    color: var(--text-dim);
    font-style: italic;
}

/* ===== Workflow Step Panel (Release Detail operational) ===== */
.wf-step {
    display: flex;
    gap: 16px;
    padding: 16px 20px;
    background: var(--bg-surface);
    border: 1px solid var(--border-default);
    border-radius: var(--radius-card);
    margin-bottom: 8px;
    transition: all 0.15s ease;
    position: relative;
}
.wf-step-done { border-left: 2px solid var(--green-accent); }
.wf-step-active { border-left: 2px solid var(--purple-accent); background: rgba(124,58,237,0.03); }
.wf-step-upcoming { border-left: 2px solid var(--border-subtle); opacity: 0.6; }
.wf-step-num {
    display: flex;
    align-items: center;
    justify-content: center;
    width: 28px; height: 28px;
    border-radius: 50%;
    flex-shrink: 0;
    font-size: 0.7rem;
    font-weight: 700;
    font-family: 'JetBrains Mono', monospace;
}
.wf-step-num-done {
    background: rgba(22,163,74,0.1);
    color: var(--green-accent);
    border: 2px solid rgba(22,163,74,0.25);
}
.wf-step-num-active {
    background: var(--purple-bg);
    color: var(--purple-accent);
    border: 2px solid var(--purple-border);
}
.wf-step-num-upcoming {
    background: var(--bg-elevated);
    color: var(--text-dim);
    border: 1.5px solid var(--border-default);
}
.wf-step-body { flex: 1; min-width: 0; }
.wf-step-title {
    font-size: 0.82rem;
    font-weight: 600;
    margin-bottom: 4px;
}
.wf-step-title-done { color: var(--green-accent); }
.wf-step-title-active { color: var(--purple-accent); }
.wf-step-title-upcoming { color: var(--text-dim); }
.wf-step-desc {
    font-size: 0.75rem;
    color: var(--text-muted);
    line-height: 1.5;
}

/* ===== Copy Button ===== */
.copy-btn {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 4px 10px;
    background: rgba(148,163,184,0.06);
    border: 1px solid var(--border-default);
    border-radius: var(--radius-sharp);
    color: var(--text-muted);
    font-size: 0.65rem;
    font-weight: 600;
    font-family: 'JetBrains Mono', monospace;
    cursor: pointer;
    transition: all 0.15s ease;
    text-transform: uppercase;
    letter-spacing: 0.04em;
}
.copy-btn:hover {
    background: var(--purple-bg);
    border-color: var(--purple-border);
    color: var(--purple-accent);
}
.copy-btn.copied {
    background: var(--purple-bg);
    border-color: var(--purple-border);
    color: var(--purple-accent);
}

/* ===== Git Instruction Steps ===== */
.git-step {
    display: flex;
    align-items: flex-start;
    gap: 10px;
    padding: 8px 0;
    border-bottom: 1px solid var(--border-subtle);
}
.git-step:last-child { border-bottom: none; }
.git-step-num {
    font-size: 0.65rem;
    color: var(--text-dim);
    font-family: 'JetBrains Mono', monospace;
    min-width: 20px;
    text-align: right;
    padding-top: 2px;
}
.git-step-cmd {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    color: var(--text-primary);
    flex: 1;
    word-break: break-all;
}
.git-step-comment {
    color: var(--text-dim);
    font-style: italic;
}

/* ===== Release Summary Card ===== */
.release-summary {
    background: var(--bg-surface);
    border: 1px solid var(--border-default);
    border-radius: var(--radius-card);
    padding: 18px 24px;
    margin: 12px 0;
    box-shadow: var(--shadow-card);
}
.release-summary-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 8px 0;
    font-size: 0.82rem;
    border-bottom: 1px solid var(--border-subtle);
}
.release-summary-row:last-child { border-bottom: none; }
.release-summary-key { color: var(--text-muted); font-weight: 500; }
.release-summary-val { color: var(--text-primary); font-weight: 600; font-family: 'JetBrains Mono', monospace; }

/* ===== Activity Strip ===== */
.activity-item {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 8px 12px;
    background: var(--bg-surface);
    border: 1px solid var(--border-subtle);
    border-radius: var(--radius-sharp);
    margin-bottom: 4px;
    font-size: 0.78rem;
    transition: background 0.1s ease;
}
.activity-item:hover { background: var(--bg-elevated); }
.activity-dot {
    width: 6px; height: 6px;
    border-radius: 50%;
    flex-shrink: 0;
}
.activity-text { color: var(--text-secondary); flex: 1; }
.activity-time {
    color: var(--text-dim);
    font-size: 0.68rem;
    font-family: 'JetBrains Mono', monospace;
    white-space: nowrap;
}

/* ===== Streamlit Widget Overrides for Light Theme ===== */

/* --- Global text inheritance — force dark text on light backgrounds --- */
.stApp, .main, .block-container,
[data-testid="stAppViewContainer"],
[data-testid="stVerticalBlock"],
[data-testid="stHorizontalBlock"] {
    color: var(--text-primary) !important;
}
.stMarkdown p, .stMarkdown li, .stMarkdown span,
.stMarkdown td, .stMarkdown th {
    color: var(--text-secondary) !important;
}
.stMarkdown h1, .stMarkdown h2, .stMarkdown h3,
.stMarkdown h4, .stMarkdown h5, .stMarkdown h6 {
    color: var(--text-primary) !important;
}
.stMarkdown a { color: var(--purple-accent) !important; }
.stMarkdown code {
    color: var(--text-primary) !important;
    background: var(--bg-elevated) !important;
}
.stMarkdown pre {
    background: var(--bg-elevated) !important;
    border: 1px solid var(--border-default) !important;
    border-radius: var(--radius-card) !important;
}
.stMarkdown pre code {
    background: transparent !important;
}

/* --- Sidebar text --- */
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] .stMarkdown p,
[data-testid="stSidebar"] .stMarkdown span {
    color: var(--text-secondary) !important;
}

/* --- Widget labels — all input types --- */
[data-testid="stWidgetLabel"] label,
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] span {
    color: var(--text-secondary) !important;
    font-size: 0.82rem !important;
    font-weight: 500 !important;
}
[data-testid="stSelectbox"] label,
[data-testid="stTextInput"] label,
[data-testid="stTextArea"] label,
[data-testid="stNumberInput"] label,
[data-testid="stFileUploader"] label,
[data-testid="stMultiSelect"] label,
[data-testid="stCheckbox"] label,
[data-testid="stRadio"] label,
[data-testid="stDateInput"] label,
[data-testid="stTimeInput"] label,
[data-testid="stSlider"] label,
[data-testid="stColorPicker"] label {
    color: var(--text-secondary) !important;
}

/* --- Helper / caption / small text --- */
.stCaption, [data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] p,
[data-testid="stCaptionContainer"] span,
div[data-testid="stMarkdownContainer"] small,
.st-emotion-cache-ue6h4q, .st-emotion-cache-1inwz65 {
    color: var(--text-dim) !important;
}
/* Streamlit help text under widgets */
[data-testid="stWidgetLabel"] + div small,
div.stTooltipIcon span,
[data-baseweb="tooltip"] div {
    color: var(--text-muted) !important;
}

/* ── Tooltip popover — force light theme ── */
[data-baseweb="tooltip"],
[data-baseweb="popover"],
[role="tooltip"],
[data-testid="stTooltipContent"],
div[class*="tooltip"],
div[class*="Tooltip"] {
    background: #FFFFFF !important;
    color: #1F2937 !important;
    border: 1px solid #E5E7EB !important;
    border-radius: 6px !important;
    box-shadow: 0 4px 12px rgba(0,0,0,0.10) !important;
}
[data-baseweb="tooltip"] *,
[data-baseweb="popover"] *,
[role="tooltip"] *,
[data-testid="stTooltipContent"] * {
    color: #1F2937 !important;
    background: transparent !important;
}

/* --- Selectbox — selected value, dropdown items --- */
[data-testid="stSelectbox"] > div > div {
    background: var(--bg-surface) !important;
    border-color: var(--border-default) !important;
    border-radius: var(--radius-card) !important;
    color: var(--text-primary) !important;
}
[data-testid="stSelectbox"] [data-baseweb="select"] span,
[data-testid="stSelectbox"] [data-baseweb="select"] div[role="combobox"],
[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    color: var(--text-primary) !important;
    -webkit-text-fill-color: var(--text-primary) !important;
}
/* Dropdown menu items */
[data-baseweb="popover"] li,
[data-baseweb="popover"] div[role="option"],
[data-baseweb="popover"] ul li,
[data-baseweb="menu"] li,
[data-baseweb="menu"] div[role="option"] {
    color: var(--text-primary) !important;
    background: var(--bg-surface) !important;
}
[data-baseweb="popover"] li:hover,
[data-baseweb="popover"] div[role="option"]:hover,
[data-baseweb="menu"] li:hover,
[data-baseweb="menu"] div[role="option"]:hover {
    background: var(--bg-elevated) !important;
}
[data-baseweb="popover"],
[data-baseweb="menu"] {
    background: var(--bg-surface) !important;
    border: 1px solid var(--border-default) !important;
    border-radius: var(--radius-card) !important;
    box-shadow: var(--shadow-elevated) !important;
}
/* Selectbox placeholder */
[data-testid="stSelectbox"] [data-baseweb="select"] input::placeholder {
    color: var(--text-dim) !important;
    -webkit-text-fill-color: var(--text-dim) !important;
}

/* --- MultiSelect — tags, values, input --- */
[data-testid="stMultiSelect"] [data-baseweb="select"] {
    background: var(--bg-surface) !important;
    border-color: var(--border-default) !important;
    border-radius: var(--radius-card) !important;
}
[data-testid="stMultiSelect"] [data-baseweb="select"] span,
[data-testid="stMultiSelect"] [data-baseweb="tag"] span {
    color: var(--text-primary) !important;
    -webkit-text-fill-color: var(--text-primary) !important;
}
[data-testid="stMultiSelect"] [data-baseweb="tag"] {
    background: var(--purple-bg) !important;
    border: 1px solid var(--purple-border) !important;
    border-radius: var(--radius-badge) !important;
}
[data-testid="stMultiSelect"] [data-baseweb="tag"] span {
    color: var(--purple-accent) !important;
    -webkit-text-fill-color: var(--purple-accent) !important;
}

/* --- Radio buttons --- */
[data-testid="stRadio"] div[role="radiogroup"] label span,
[data-testid="stRadio"] div[role="radiogroup"] label p {
    color: var(--text-primary) !important;
}

/* --- Checkbox --- */
[data-testid="stCheckbox"] label span,
[data-testid="stCheckbox"] label p {
    color: var(--text-primary) !important;
}
[data-testid="stCheckbox"] label span[data-baseweb="checkbox"] {
    border-color: var(--border-strong) !important;
}

/* --- File uploader --- */
[data-testid="stFileUploader"] section {
    background: var(--bg-surface) !important;
    border: 1px dashed var(--border-default) !important;
    border-radius: 10px !important;
    transition: border-color 0.15s ease;
}
[data-testid="stFileUploader"] section:hover {
    border-color: var(--purple-border) !important;
}
[data-testid="stFileUploader"] section span,
[data-testid="stFileUploader"] section p,
[data-testid="stFileUploader"] section div,
[data-testid="stFileUploader"] section small {
    color: var(--text-secondary) !important;
}
[data-testid="stFileUploader"] button {
    color: var(--purple-accent) !important;
    border-color: rgba(124,58,237,0.2) !important;
    border-radius: 8px !important;
}
/* Uploaded file name and metadata */
[data-testid="stFileUploader"] [data-testid="stMarkdownContainer"],
[data-testid="stFileUploader"] .uploadedFileName,
[data-testid="stFileUploader"] div[data-testid="stMarkdownContainer"] span {
    color: var(--text-primary) !important;
}

/* --- TextArea --- */
[data-testid="stTextArea"] textarea {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
    border-color: var(--border-default) !important;
    border-radius: var(--radius-card) !important;
    color: var(--text-primary) !important;
    -webkit-text-fill-color: var(--text-primary) !important;
    font-family: 'JetBrains Mono', monospace;
}
[data-testid="stTextArea"] div[data-baseweb="base-input"],
[data-testid="stTextArea"] div[data-baseweb="textarea"] {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
}
[data-testid="stTextArea"] textarea:focus {
    border-color: var(--purple-border) !important;
    box-shadow: 0 0 0 3px rgba(124,58,237,0.08) !important;
}
[data-testid="stTextArea"] textarea::placeholder {
    color: var(--text-dim) !important;
    -webkit-text-fill-color: var(--text-dim) !important;
}


/* ================================================================
   VISIBILITY FIXES — Force light backgrounds and dark text
   everywhere Streamlit's default dark theme leaks through
   ================================================================ */

/* === Core app canvas === */
.stApp, .main .block-container,
[data-testid="stAppViewContainer"] > section > div {
    background-color: var(--bg-base) !important;
}

/* === GLOBAL baseweb input wrapper catch-all ===
   This is the root cause: Streamlit's baseweb wraps every input
   in a div[data-baseweb="base-input"] that inherits the dark theme.
   Force white + dark text on ALL of them universally. */
div[data-baseweb="base-input"],
div[data-baseweb="input"] {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
}
div[data-baseweb="base-input"] input,
div[data-baseweb="input"] input,
div[data-baseweb="base-input"] textarea,
div[data-baseweb="input"] textarea {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
    color: var(--text-primary) !important;
    -webkit-text-fill-color: var(--text-primary) !important;
}
/* Password fields specifically */
div[data-baseweb="base-input"] input[type="password"],
div[data-baseweb="input"] input[type="password"] {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
    color: var(--text-primary) !important;
    -webkit-text-fill-color: var(--text-primary) !important;
}

/* === MultiSelect container + inner box === */
[data-testid="stMultiSelect"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"],
[data-testid="stMultiSelect"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] [data-baseweb="select"] > div > div,
[data-testid="stMultiSelect"] div[data-baseweb="base-input"],
[data-testid="stMultiSelect"] div[data-baseweb="input"] {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
    color: var(--text-primary) !important;
    border-color: var(--border-default) !important;
}

/* === MultiSelect selected tags — light purple chip, dark text === */
[data-testid="stMultiSelect"] [data-baseweb="tag"],
[data-testid="stMultiSelect"] span[data-baseweb="tag"] {
    background: var(--purple-bg) !important;
    background-color: var(--purple-bg) !important;
    border: 1px solid var(--purple-border) !important;
    color: var(--purple-accent) !important;
}
[data-testid="stMultiSelect"] [data-baseweb="tag"] span,
[data-testid="stMultiSelect"] [data-baseweb="tag"] div,
[data-testid="stMultiSelect"] [data-baseweb="tag"] p {
    color: var(--purple-accent) !important;
    -webkit-text-fill-color: var(--purple-accent) !important;
}
/* Delete (×) button inside tag */
[data-testid="stMultiSelect"] [data-baseweb="tag"] [role="presentation"],
[data-testid="stMultiSelect"] [data-baseweb="tag"] svg {
    color: var(--purple-accent) !important;
    fill: var(--purple-accent) !important;
}

/* === MultiSelect unselected values (the combo text) === */
[data-testid="stMultiSelect"] [data-baseweb="select"] input,
[data-testid="stMultiSelect"] [data-baseweb="select"] input::placeholder {
    color: var(--text-primary) !important;
    -webkit-text-fill-color: var(--text-primary) !important;
    background: transparent !important;
}

/* === Selectbox container — selected value + arrow === */
[data-testid="stSelectbox"] [data-baseweb="select"],
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stSelectbox"] div[data-baseweb="base-input"],
[data-testid="stSelectbox"] div[data-baseweb="input"] {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
    color: var(--text-primary) !important;
}
[data-testid="stSelectbox"] [data-baseweb="select"] div,
[data-testid="stSelectbox"] [data-baseweb="select"] span {
    color: var(--text-primary) !important;
    -webkit-text-fill-color: var(--text-primary) !important;
    background: transparent !important;
}

/* === Dropdown popover list items === */
[data-baseweb="popover"] [role="listbox"],
[data-baseweb="popover"] ul,
[data-baseweb="menu"] [role="listbox"],
[data-baseweb="menu"] ul {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
}
[data-baseweb="popover"] li *,
[data-baseweb="popover"] [role="option"] *,
[data-baseweb="menu"] li *,
[data-baseweb="menu"] [role="option"] * {
    color: var(--text-primary) !important;
    -webkit-text-fill-color: var(--text-primary) !important;
    background: transparent !important;
}
[data-baseweb="popover"] [aria-selected="true"],
[data-baseweb="popover"] [role="option"]:hover,
[data-baseweb="menu"] [aria-selected="true"],
[data-baseweb="menu"] [role="option"]:hover {
    background: var(--purple-bg) !important;
    background-color: var(--purple-bg) !important;
}

/* === File uploader — uploaded file row === */
[data-testid="stFileUploader"] [data-testid="stFileUploaderFile"],
[data-testid="stFileUploader"] [data-testid="stFileUploaderFileName"],
[data-testid="stFileUploader"] li,
[data-testid="stFileUploader"] li *,
[data-testid="stFileUploader"] .uploadedFile,
[data-testid="stFileUploader"] .uploadedFile * {
    color: var(--text-primary) !important;
    -webkit-text-fill-color: var(--text-primary) !important;
    background: transparent !important;
}
[data-testid="stFileUploaderDeleteBtn"],
[data-testid="stFileUploaderDeleteBtn"] *,
[data-testid="stFileUploader"] button[title="Delete"] {
    color: var(--text-muted) !important;
}

/* === Primary buttons — always white text, never invisible === */
button[data-testid="baseButton-primary"],
button[kind="primary"],
[data-testid="stFormSubmitButton"] > button,
.stButton > button[kind="primary"],
button[data-testid="baseButton-primary"] *,
button[kind="primary"] * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    background-color: var(--purple-accent) !important;
}

/* === Secondary buttons — dark text on light bg === */
button[data-testid="baseButton-secondary"],
button[kind="secondary"],
.stButton > button[kind="secondary"] {
    color: var(--text-primary) !important;
    -webkit-text-fill-color: var(--text-primary) !important;
    background: #FFFFFF !important;
    border-color: var(--border-default) !important;
}

/* === Sidebar nav buttons (the inactive ones) === */
[data-testid="stSidebar"] button[data-testid="baseButton-secondary"],
[data-testid="stSidebar"] .stButton > button {
    color: var(--text-secondary) !important;
    -webkit-text-fill-color: var(--text-secondary) !important;
    background: transparent !important;
    border-color: transparent !important;
    text-align: left !important;
}
[data-testid="stSidebar"] button[data-testid="baseButton-secondary"]:hover,
[data-testid="stSidebar"] .stButton > button:hover {
    background: var(--bg-elevated) !important;
    color: var(--text-primary) !important;
}

/* === Nav-active label (purple bar) — white text === */
.nav-active, .nav-active * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}

/* === Metric widgets === */
[data-testid="stMetric"] label,
[data-testid="stMetric"] [data-testid="stMetricLabel"] p,
[data-testid="stMetric"] [data-testid="stMetricLabel"] span {
    color: var(--text-muted) !important;
    -webkit-text-fill-color: var(--text-muted) !important;
}
[data-testid="stMetric"] [data-testid="stMetricValue"],
[data-testid="stMetric"] [data-testid="stMetricValue"] div {
    color: var(--text-primary) !important;
    -webkit-text-fill-color: var(--text-primary) !important;
}

/* === Alert / info / warning / error boxes === */
[data-testid="stAlert"],
[data-testid="stAlert"] *,
.stAlert, .stAlert * {
    color: var(--text-primary) !important;
}
[data-testid="stAlert"][data-baseweb="notification"][kind="info"] {
    background: #EFF6FF !important;
    border-color: #BFDBFE !important;
}
[data-testid="stAlert"][data-baseweb="notification"][kind="warning"] {
    background: #FFFBEB !important;
    border-color: #FDE68A !important;
}
[data-testid="stAlert"][data-baseweb="notification"][kind="error"] {
    background: #FEF2F2 !important;
    border-color: #FECACA !important;
}
[data-testid="stAlert"][data-baseweb="notification"][kind="success"] {
    background: #F0FDF4 !important;
    border-color: #BBF7D0 !important;
}

/* === Dataframe / table text === */
[data-testid="stDataFrame"] *,
.dataframe *, iframe {
    color: var(--text-primary) !important;
}

/* === Code blocks === */
[data-testid="stCode"] code,
[data-testid="stCode"] pre,
.stCode code, .stCode pre {
    color: var(--text-primary) !important;
    background: var(--bg-elevated) !important;
}

/* === Spinner text === */
[data-testid="stSpinner"] p,
[data-testid="stSpinner"] span {
    color: var(--text-secondary) !important;
}

/* === Expander header === */
[data-testid="stExpander"] summary span,
[data-testid="stExpander"] summary p,
details summary span {
    color: var(--text-primary) !important;
    -webkit-text-fill-color: var(--text-primary) !important;
}

/* === Tab labels === */
.stTabs [data-baseweb="tab"] p,
.stTabs [data-baseweb="tab"] span {
    color: inherit !important;
}

/* ================================================================ */


[data-testid="stNumberInput"] input {
    background: var(--bg-surface) !important;
    border-color: var(--border-default) !important;
    color: var(--text-primary) !important;
    -webkit-text-fill-color: var(--text-primary) !important;
}
[data-testid="stNumberInput"] button {
    color: var(--text-secondary) !important;
    border-color: var(--border-default) !important;
}

/* --- DateInput / TimeInput --- */
[data-testid="stDateInput"] input,
[data-testid="stTimeInput"] input {
    color: var(--text-primary) !important;
    -webkit-text-fill-color: var(--text-primary) !important;
    background: var(--bg-surface) !important;
}

/* --- Slider value label --- */
[data-testid="stSlider"] div[data-testid="stTickBarMin"],
[data-testid="stSlider"] div[data-testid="stTickBarMax"],
[data-testid="stSlider"] div[data-baseweb="slider"] div {
    color: var(--text-secondary) !important;
}

/* --- Expander --- */
[data-testid="stExpander"] {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
    border: 1px solid var(--border-default) !important;
    border-radius: 10px !important;
    box-shadow: var(--shadow-card);
}
[data-testid="stExpander"] > details {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
}
[data-testid="stExpander"] summary,
[data-testid="stExpander"] > details > summary {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
    color: var(--text-primary) !important;
    font-weight: 600 !important;
    border-radius: 10px !important;
}
[data-testid="stExpander"] summary *,
[data-testid="stExpander"] summary span,
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] [data-testid="stMarkdownContainer"] {
    color: var(--text-primary) !important;
    font-weight: 600 !important;
    background: transparent !important;
}
[data-testid="stExpander"] [data-testid="stExpanderDetails"] {
    background: #FFFFFF !important;
    background-color: #FFFFFF !important;
}
[data-testid="stExpander"] [data-testid="stExpanderDetails"] p,
[data-testid="stExpander"] [data-testid="stExpanderDetails"] span {
    color: var(--text-secondary) !important;
    font-weight: 400 !important;
}

/* --- Tabs text --- */
.stTabs [data-baseweb="tab"] {
    color: var(--text-muted) !important;
}
.stTabs [aria-selected="true"] {
    color: var(--purple-accent) !important;
}

/* --- Alert / info / warning / success boxes --- */
[data-testid="stAlert"] {
    border-radius: var(--radius-card) !important;
}
[data-testid="stAlert"] p,
[data-testid="stAlert"] span {
    color: var(--text-primary) !important;
}

/* --- Toast / notification text --- */
[data-testid="stToast"] div,
[data-testid="stToast"] p {
    color: var(--text-primary) !important;
}

/* --- Dataframe / table widget text --- */
[data-testid="stDataFrame"] th,
[data-testid="stDataFrame"] td,
[data-testid="stTable"] th,
[data-testid="stTable"] td {
    color: var(--text-primary) !important;
}
[data-testid="stDataFrame"] th,
[data-testid="stTable"] th {
    background: #F4F5F7 !important;
    color: var(--text-secondary) !important;
    font-weight: 700 !important;
}

/* --- Secondary / ghost buttons text (exclude sidebar nav) --- */
[data-testid="stMain"] button[data-testid="stBaseButton-secondary"],
[data-testid="stMain"] .stButton > button:not([kind="primary"]):not([data-testid="stBaseButton-primary"]) {
    color: var(--purple-accent) !important;
    border-color: rgba(124,58,237,0.22) !important;
    background: rgba(124,58,237,0.04) !important;
    border-radius: 8px !important;
    font-weight: 600 !important;
    font-size: 0.82rem !important;
    transition: all 0.18s ease;
    letter-spacing: -0.005em;
}
[data-testid="stMain"] button[data-testid="stBaseButton-secondary"]:hover,
[data-testid="stMain"] .stButton > button:not([kind="primary"]):not([data-testid="stBaseButton-primary"]):hover {
    color: var(--purple-accent) !important;
    border-color: rgba(124,58,237,0.35) !important;
    background: rgba(124,58,237,0.08) !important;
    box-shadow: 0 1px 4px rgba(124,58,237,0.12) !important;
}

/* --- Disabled state --- */
button:disabled, input:disabled, textarea:disabled,
[data-testid="stSelectbox"][aria-disabled="true"] div {
    color: var(--text-dim) !important;
    -webkit-text-fill-color: var(--text-dim) !important;
    opacity: 0.6;
}

/* --- Download button text --- */
[data-testid="stDownloadButton"] button {
    color: var(--text-secondary) !important;
    background: var(--bg-surface) !important;
    border-color: var(--border-default) !important;
}
[data-testid="stDownloadButton"] button:hover {
    color: var(--purple-accent) !important;
    border-color: var(--purple-border) !important;
}

/* --- Spinner text --- */
[data-testid="stSpinner"] div,
[data-testid="stSpinner"] span {
    color: var(--text-muted) !important;
}

/* --- Status widget text --- */
[data-testid="stStatusWidget"] div,
[data-testid="stStatusWidget"] span,
[data-testid="stStatusWidget"] p {
    color: var(--text-secondary) !important;
}

/* --- Empty state text (st.empty, st.write with no data) --- */
.element-container .stMarkdown:empty + div,
[data-testid="stMarkdownContainer"] p:only-child {
    color: var(--text-secondary);
}

/* --- JSON viewer text --- */
[data-testid="stJson"] {
    background: var(--bg-elevated) !important;
    border: 1px solid var(--border-default) !important;
    border-radius: var(--radius-card) !important;
}
[data-testid="stJson"] span {
    color: var(--text-primary) !important;
}

/* --- Metric delta text --- */
[data-testid="stMetricDelta"] {
    color: var(--text-secondary) !important;
}

/* ── Pulse animation for live job dot ── */
@keyframes pulse {
    0%   { opacity: 1; transform: scale(1); }
    50%  { opacity: 0.5; transform: scale(1.3); }
    100% { opacity: 1; transform: scale(1); }
}

</style>

<script>
function copyToClipboard(elementId, btnId) {
    var el = document.getElementById(elementId);
    if (!el) return;
    var text = el.innerText || el.textContent;
    navigator.clipboard.writeText(text).then(function() {
        var btn = document.getElementById(btnId);
        if (btn) {
            btn.classList.add('copied');
            btn.innerHTML = 'COPIED';
            setTimeout(function() {
                btn.classList.remove('copied');
                btn.innerHTML = 'COPY';
            }, 2000);
        }
    });
}
</script>
"""

# ---------------------------------------------------------------------------
# SVG Icons (inline, no external deps)
# ---------------------------------------------------------------------------

ICON_SHIELD = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>'
ICON_CHECK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>'
ICON_ALERT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>'
ICON_CLOCK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>'
ICON_GIT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><line x1="3" y1="12" x2="9" y2="12"/><line x1="15" y1="12" x2="21" y2="12"/></svg>'
ICON_TERMINAL = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="4 17 10 11 4 5"/><line x1="12" y1="19" x2="20" y2="19"/></svg>'
ICON_PACKAGE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="16.5" y1="9.4" x2="7.5" y2="4.21"/><path d="M21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73l7 4a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16z"/><polyline points="3.27 6.96 12 12.01 20.73 6.96"/><line x1="12" y1="22.08" x2="12" y2="12"/></svg>'
ICON_LOCK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>'


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def inject_css():
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def status_badge(status: str, release=None) -> str:
    """Render a status badge. Optionally pass full release dict for richer sub-states."""
    m = {
        "published": ("Published", "published", ICON_CHECK),
        "pending_publish": ("Awaiting Commit", "pending", ICON_CLOCK),
        "draft": ("Draft", "draft", ""),
        "failed": ("Failed", "failed", ICON_ALERT),
    }
    label, cls, icon = m.get(status, (status.replace("_", " ").title(), "draft", ""))
    # Derive richer sub-states from release data without inventing backend states
    if release and status == "pending_publish":
        created = release.get("created_at", "")
        if created:
            try:
                dt = datetime.fromisoformat(created.replace("Z", "+00:00").split("+")[0])
                age_hours = (datetime.now() - dt).total_seconds() / 3600
                if age_hours > 48:
                    label = "Needs Attention"
                    cls = "failed"
                    icon = ICON_ALERT
            except Exception:
                pass
    if release and status == "published":
        has_jira = bool(release.get("jira_epic_key"))
        conf = release.get("publish_confirmation")
        if has_jira and conf:
            label = "Published"
        elif conf and not has_jira:
            label = "Published"  # Jira may have failed but release is confirmed
    icon_html = f'<span style="display:inline-flex;width:12px;height:12px;">{icon}</span>' if icon else ""
    return f'<span class="badge badge-{cls}">{icon_html}{label}</span>'


def type_badge(rt: str) -> str:
    if rt == "hot_fix":
        return '<span class="badge badge-hotfix">Hot Fix</span>'
    return '<span class="badge badge-sprint">Sprint</span>'


def change_sym(ct: str) -> str:
    return {"added": '<span class="change-added">+</span>',
            "modified": '<span class="change-modified">~</span>',
            "removed": '<span class="change-removed">&minus;</span>'
            }.get(ct, '<span class="change-none">&middot;</span>')


def fmt_date(iso: str) -> str:
    if not iso:
        return "\u2014"
    return iso[:10]


def relative_time(iso: str) -> str:
    if not iso:
        return ""
    try:
        dt = datetime.fromisoformat(iso.replace("Z", "+00:00").split("+")[0])
        delta = datetime.now(tz=None) - dt
        secs = int(delta.total_seconds())
        if secs < 60:
            return "just now"
        if secs < 3600:
            return f"{secs // 60}m ago"
        if secs < 86400:
            return f"{secs // 3600}h ago"
        d = secs // 86400
        if d == 1:
            return "yesterday"
        if d < 30:
            return f"{d}d ago"
        return fmt_date(iso)
    except Exception:
        return fmt_date(iso)


def derive_jira_status(rel: dict) -> tuple:
    """Derive Jira lifecycle status from release data.
    Returns (status_key, label, badge_cls) where status_key is one of:
    not_applicable, not_requested, pending, created, stub, failed
    """
    status = rel.get("status", "")
    jira_key = rel.get("jira_epic_key")
    jira_url = rel.get("jira_epic_url")
    conf = rel.get("publish_confirmation")

    if status in ("draft", "pending_publish"):
        return ("not_requested", "Not Requested", "draft")
    if status == "failed":
        return ("not_applicable", "N/A", "draft")
    # published
    if jira_key and jira_url:
        return ("created", f"Created ({jira_key})", "published")
    if jira_key and not jira_url:
        return ("created", f"Created ({jira_key})", "published")
    # published but no jira key — stub mode or failed
    if conf:
        return ("stub", "Stub Mode — Not Created", "pending")
    return ("failed", "Creation Failed", "failed")


def verification_label(conf: dict) -> str:
    """Human-readable verification method label."""
    if not conf:
        return "—"
    vd = conf.get("verification_details", {})
    method = vd.get("method") or vd.get("verification_method", "unknown")
    labels = {
        "format_only": "Format Only (hex validated)",
        "provider_confirmed": "Provider Confirmed (remote verified)",
        "provider_unavailable": "Format Only (provider unavailable)",
        "provider_mismatch": "Provider Mismatch (not found on remote)",
    }
    return labels.get(method, method)


def derive_verification_status(rel: dict) -> tuple:
    """Derive verification lifecycle status from release data.
    Returns (status_key, label, badge_cls, description) where status_key is one of:
    not_submitted, format_valid, provider_confirmed, provider_unavailable, provider_mismatch, failed
    """
    status = rel.get("status", "")
    conf = rel.get("publish_confirmation")

    if status in ("draft", "pending_publish") and not conf:
        return ("not_submitted", "Not Submitted", "draft",
                "Commit hash has not been submitted yet")
    if status == "failed":
        return ("failed", "Failed", "failed",
                "Release is in failed state")
    if not conf:
        return ("not_submitted", "Not Submitted", "draft",
                "No confirmation record exists")

    vd = conf.get("verification_details", {})
    method = vd.get("method", "unknown")
    is_stub = vd.get("provider_stub", True)
    provider = vd.get("provider", "stub")

    if method == "provider_confirmed":
        return ("provider_confirmed", "Provider Confirmed", "published",
                f"Hash verified on remote via {provider}")
    if method == "provider_mismatch":
        return ("provider_mismatch", "Provider Mismatch", "failed",
                f"Hash not found on remote ({provider})")
    if method == "format_only":
        if is_stub:
            return ("format_valid", "Format Valid (Stub)", "pending",
                    "Hash format validated — provider is stub, no remote verification")
        return ("provider_unavailable", "Format Valid (Provider Down)", "pending",
                f"Hash format validated — provider ({provider}) unreachable")

    return ("format_valid", "Format Valid", "pending",
            "Hash format validated")


def audit_event_style(action: str) -> tuple:
    """Return (dot_color, icon) for an audit event action string.
    Handles all known lifecycle events consistently."""
    a = action.lower().replace(" ", "_")
    if "publish_confirmed" in a or "published" in a:
        return "var(--green-accent)", ICON_CHECK
    if "verification" in a:
        return "var(--cyan-accent)", ICON_SHIELD
    if "commit_hash" in a or "hash_submitted" in a:
        return "var(--amber-accent)", ICON_GIT
    if "jira" in a:
        return "var(--indigo-accent)", ICON_PACKAGE
    if "prepare" in a:
        return "var(--amber-accent)", ICON_PACKAGE
    if "fail" in a:
        return "var(--red-accent)", ICON_ALERT
    return "var(--text-dim)", ICON_CLOCK


def build_stepper(steps):
    """Build stepper HTML from list of (label, state, number) tuples.
    state: 'done', 'active', 'upcoming'"""
    html = '<div class="stepper">'
    for i, (label, state) in enumerate(steps):
        num = i + 1
        if state == "done":
            icon_html = f'<span class="step-icon step-icon-done">{ICON_CHECK}</span>'
        elif state == "active":
            icon_html = f'<span class="step-icon step-icon-active">{num}</span>'
        else:
            icon_html = f'<span class="step-icon step-icon-upcoming">{num}</span>'

        if i > 0:
            sep_cls = "step-sep-done" if state == "done" else ("step-sep-active" if state == "active" else "step-sep-upcoming")
            html += f'<span class="step-sep {sep_cls}"></span>'

        html += f'<span class="step step-{state}">{icon_html}{label}</span>'
    html += '</div>'
    return html


def workflow_stepper(status: str, release=None) -> str:
    """Build stepper reflecting real lifecycle: Prepared → Awaiting Commit → Hash Confirmed → Jira Created → Published.
    Uses release data to derive sub-states without inventing backend states."""
    if status == "failed":
        return build_stepper([
            ("Prepared", "done"),
            ("Failed", "active"),
            ("Confirm Hash", "upcoming"),
            ("Published", "upcoming"),
        ])
    if status == "draft":
        return build_stepper([
            ("Draft", "active"),
            ("Awaiting Commit", "upcoming"),
            ("Confirm Hash", "upcoming"),
            ("Published", "upcoming"),
        ])
    if status == "pending_publish":
        return build_stepper([
            ("Prepared", "done"),
            ("Awaiting Commit", "active"),
            ("Confirm Hash", "upcoming"),
            ("Published", "upcoming"),
        ])
    if status == "published":
        has_jira = bool(release and release.get("jira_epic_key")) if release else True
        return build_stepper([
            ("Prepared", "done"),
            ("Committed", "done"),
            ("Confirmed", "done"),
            ("Published" + (" + Tracked" if has_jira else ""), "done"),
        ])
    return build_stepper([
        ("Prepared", "upcoming"),
        ("Awaiting Commit", "upcoming"),
        ("Confirm Hash", "upcoming"),
        ("Published", "upcoming"),
    ])


def cmd_panel(label: str, lang: str, content: str) -> str:
    """Render a code/command panel styled like 21st.dev CodeBlock."""
    return (
        f'<div class="cmd-panel">'
        f'<div class="cmd-panel-header">'
        f'<span class="cmd-panel-label">{label}</span>'
        f'<span class="cmd-panel-lang">{lang}</span>'
        f'</div>'
        f'<div class="cmd-panel-body">{content}</div>'
        f'</div>'
    )



# ── Monoline SVG icons (enterprise-grade, matches reference design) ──────────
# Each icon is a 20×20 viewBox SVG. Rendered via inline HTML.
_SVG_ICONS: dict[str, str] = {
    # Knowledge Base categories
    "release": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M9 11l3 3L22 4"/><path d="M21 12v7a2 2 0 01-2 2H5a2 2 0 01-2-2V5a2 2 0 012-2h11"/></svg>',
    "jira":    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>',
    "fp":      '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>',
    "training":'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M22 10v6M2 10l10-5 10 5-10 5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/></svg>',
    "sensor":  '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.55a11 11 0 0114.08 0"/><path d="M1.42 9a16 16 0 0121.16 0"/><path d="M8.53 16.11a6 6 0 016.95 0"/><line x1="12" y1="20" x2="12.01" y2="20"/></svg>',
    "infra":   '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="20" height="14" rx="2"/><path d="M8 21h8M12 17v4"/></svg>',
    # UI actions / section markers
    "key":     '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="7.5" cy="15.5" r="5.5"/><path d="M21 2l-9.6 9.6M15.5 7.5L19 4M13 10l1.5 1.5"/></svg>',
    "submit":  '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/></svg>',
    "jobs":    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><polyline points="14 2 14 8 20 8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/><polyline points="10 9 9 9 8 9"/></svg>',
    "refresh": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><polyline points="23 4 23 10 17 10"/><path d="M20.49 15a9 9 0 11-2.12-9.36L23 10"/></svg>',
    "search":  '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>',
    "page":    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>',
    "validate":'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>',
    "warning": '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86L1.82 18a2 2 0 001.71 3h16.94a2 2 0 001.71-3L13.71 3.86a2 2 0 00-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>',
    "error":   '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>',
    "check":   '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 11-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>',
    "pin":     '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z"/><circle cx="12" cy="10" r="3"/></svg>',
    "link":    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M18 13v6a2 2 0 01-2 2H5a2 2 0 01-2-2V8a2 2 0 012-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg>',
    "settings":'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 010 2.83 2 2 0 01-2.83 0l-.06-.06a1.65 1.65 0 00-1.82-.33 1.65 1.65 0 00-1 1.51V21a2 2 0 01-2 2 2 2 0 01-2-2v-.09A1.65 1.65 0 009 19.4a1.65 1.65 0 00-1.82.33l-.06.06a2 2 0 01-2.83 0 2 2 0 010-2.83l.06-.06A1.65 1.65 0 004.68 15a1.65 1.65 0 00-1.51-1H3a2 2 0 01-2-2 2 2 0 012-2h.09A1.65 1.65 0 004.6 9a1.65 1.65 0 00-.33-1.82l-.06-.06a2 2 0 010-2.83 2 2 0 012.83 0l.06.06A1.65 1.65 0 009 4.68a1.65 1.65 0 001-1.51V3a2 2 0 012-2 2 2 0 012 2v.09a1.65 1.65 0 001 1.51 1.65 1.65 0 001.82-.33l.06-.06a2 2 0 012.83 0 2 2 0 010 2.83l-.06.06A1.65 1.65 0 0019.4 9a1.65 1.65 0 001.51 1H21a2 2 0 012 2 2 2 0 01-2 2h-.09a1.65 1.65 0 00-1.51 1z"/></svg>',
}


def svg_icon(name: str, size: int = 16, color: str = "currentColor", extra_style: str = "") -> str:
    """Return an inline SVG icon wrapped in a <span> for use inside st.markdown HTML."""
    raw = _SVG_ICONS.get(name, _SVG_ICONS["page"])
    # Inject width/height/color into the SVG tag
    svg = raw.replace(
        'stroke="currentColor"',
        f'stroke="{color}"',
    ).replace(
        "<svg ",
        f'<svg width="{size}" height="{size}" style="vertical-align:-3px;flex-shrink:0;{extra_style}" ',
    )
    return f'<span class="icon-wrap">{svg}</span>'


def page_header(title: str, subtitle: str = "") -> None:
    sub_html = f'<div class="page-header-sub">{subtitle}</div>' if subtitle else ""
    st.markdown(f'<div class="page-header"><h2>{title}</h2>{sub_html}</div>', unsafe_allow_html=True)


def get_headers():
    token = st.session_state.get("token")
    return {"Authorization": f"Bearer {token}"} if token else {}


def api_get(path, **kw):
    try:
        return requests.get(f"{API}{path}", headers=get_headers(), **kw)
    except requests.ConnectionError:
        st.error(f"Cannot reach backend at {API}. Is it running?")
        st.stop()


def api_post(path, **kw):
    try:
        return requests.post(f"{API}{path}", headers=get_headers(), **kw)
    except requests.ConnectionError:
        st.error(f"Cannot reach backend at {API}. Is it running?")
        st.stop()


def api_post_json(path, data):
    try:
        return requests.post(f"{API}{path}", json=data, headers=get_headers())
    except requests.ConnectionError:
        st.error(f"Cannot reach backend at {API}. Is it running?")
        st.stop()


def nav_to(page, **extra):
    st.session_state.page = page
    for k, v in extra.items():
        st.session_state[k] = v
    st.rerun()


# ---------------------------------------------------------------------------
# Login
# ---------------------------------------------------------------------------

def login_page():
    inject_css()
    _, center, _ = st.columns([1, 1.2, 1])
    with center:
        st.markdown("")
        st.markdown("")
        st.markdown(
            f'<div class="login-shell">'
            f'<div class="login-brand">'
            f'<div class="login-shield"><span style="color:var(--purple-accent);width:24px;height:24px;display:inline-flex;">{ICON_SHIELD}</span></div>'
            f'<h3>Detection Engineering Hub</h3>'
            f'<div class="login-brand-sub">// internal release console</div>'
            f'</div>'
            f'</div>',
            unsafe_allow_html=True)

        with st.form("login"):
            username = st.text_input("Username", placeholder="Enter username")
            password = st.text_input("Password", type="password", placeholder="Enter password")
            go = st.form_submit_button("Sign In", use_container_width=True, type="primary")
        if go and username and password:
            with st.spinner("Authenticating..."):
                try:
                    resp = requests.post(f"{API}/api/auth/login",
                                         json={"username": username, "password": password})
                except requests.ConnectionError:
                    st.error(f"Cannot reach backend at {API}.")
                    return
                if resp.ok:
                    d = resp.json()
                    st.session_state.update(token=d["access_token"],
                                            username=d["username"],
                                            role=d["role"])
                    st.rerun()
                else:
                    try:
                        detail = resp.json().get("detail", "Invalid credentials")
                    except Exception:
                        detail = resp.text or "Invalid credentials"
                    st.error(detail)
        elif go:
            st.warning("Enter both username and password.")

        st.markdown(
            '<p style="color:var(--text-dim);font-size:0.75rem;text-align:center;margin-top:16px;">'
            'Demo accounts: <b style="color:var(--text-secondary);">researcher</b>/researcher123 &middot; '
            '<b style="color:var(--text-secondary);">admin</b>/admin123 &middot; '
            '<b style="color:var(--text-secondary);">viewer</b>/viewer123</p>',
            unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

def dashboard_page():
    page_header("Dashboard", "// release operations overview")

    resp = api_get("/api/releases/?limit=50")
    if not resp.ok:
        st.error("Failed to load releases")
        return
    releases = resp.json()

    total = len(releases)
    published = [x for x in releases if x["status"] == "published"]
    pending = [x for x in releases if x["status"] == "pending_publish"]
    failed = [x for x in releases if x["status"] == "failed"]
    hotfixes = [x for x in releases if x["release_type"] == "hot_fix"]

    # Derive "needs attention" — pending > 48 hours
    needs_attention = []
    normal_pending = []
    for rel in pending:
        try:
            dt = datetime.fromisoformat(rel["created_at"].replace("Z", "+00:00").split("+")[0])
            age_hours = (datetime.now() - dt).total_seconds() / 3600
            if age_hours > 48:
                needs_attention.append(rel)
            else:
                normal_pending.append(rel)
        except Exception:
            normal_pending.append(rel)

    # -- Metrics row --
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1:
        st.markdown(
            f'<div class="cyber-metric" style="--metric-color:var(--purple-accent);">'
            f'<div class="cyber-metric-value">{total}</div>'
            f'<div class="cyber-metric-label"><span class="cyber-metric-dot dot-indigo"></span>Total</div>'
            f'</div>', unsafe_allow_html=True)
    with c2:
        st.markdown(
            f'<div class="cyber-metric" style="--metric-color:var(--green-accent);">'
            f'<div class="cyber-metric-value">{len(published)}</div>'
            f'<div class="cyber-metric-label"><span class="cyber-metric-dot dot-green"></span>Published</div>'
            f'</div>', unsafe_allow_html=True)
    with c3:
        st.markdown(
            f'<div class="cyber-metric" style="--metric-color:var(--amber-accent);">'
            f'<div class="cyber-metric-value">{len(pending)}</div>'
            f'<div class="cyber-metric-label"><span class="cyber-metric-dot dot-amber"></span>Awaiting Commit</div>'
            f'</div>', unsafe_allow_html=True)
    with c4:
        n_attn = len(needs_attention) + len(failed)
        st.markdown(
            f'<div class="cyber-metric" style="--metric-color:var(--red-accent);">'
            f'<div class="cyber-metric-value">{n_attn}</div>'
            f'<div class="cyber-metric-label"><span class="cyber-metric-dot dot-red"></span>Needs Attention</div>'
            f'</div>', unsafe_allow_html=True)
    with c5:
        st.markdown(
            f'<div class="cyber-metric" style="--metric-color:var(--orange-accent);">'
            f'<div class="cyber-metric-value">{len(hotfixes)}</div>'
            f'<div class="cyber-metric-label"><span class="cyber-metric-dot dot-orange"></span>Hot Fixes</div>'
            f'</div>', unsafe_allow_html=True)

    # -- Just-prepared success --
    if st.session_state.pop("_just_prepared", None):
        prepared_v = st.session_state.pop("_prepared_version", "")
        st.markdown(
            f'<div class="success-banner">'
            f'<span style="color:var(--green-accent);width:18px;height:18px;flex-shrink:0;display:inline-flex;margin-top:1px;">{ICON_CHECK}</span>'
            f'<div><b>Release v{prepared_v} prepared successfully.</b> '
            f'Open it below to review changes and confirm your commit.</div>'
            f'</div>', unsafe_allow_html=True)

    # -- Two-column layout: Attention queue + Recent activity --
    col_left, col_right = st.columns([3, 2])

    with col_left:
        # -- Needs Attention (failed + stale pending) --
        attn_items = failed + needs_attention
        if attn_items:
            st.markdown(f'<div class="sec">Needs Attention ({len(attn_items)})</div>', unsafe_allow_html=True)
            for rel in attn_items:
                t_badge = type_badge(rel["release_type"])
                age = relative_time(rel["created_at"])
                is_failed = rel["status"] == "failed"
                tag_label = "FAILED" if is_failed else "STALE — OVER 48H"
                tag_color = "var(--red-accent)" if is_failed else "var(--amber-accent)"
                tag_bg = "rgba(239,68,68,0.06)" if is_failed else "rgba(234,179,8,0.06)"
                tag_border = "rgba(239,68,68,0.15)" if is_failed else "rgba(234,179,8,0.15)"
                st.markdown(
                    f'<div class="attention-card-v2" style="border-left:3px solid {tag_color};">'
                    f'<div class="attention-card-v2-header">'
                    f'<div style="display:flex;align-items:center;gap:10px;">'
                    f'<b style="color:var(--text-primary);font-family:JetBrains Mono,monospace;font-size:0.95rem;">v{rel["version"]}</b>'
                    f'{t_badge}'
                    f'</div>'
                    f'<span style="color:{tag_color};font-size:0.62rem;font-weight:700;font-family:JetBrains Mono,monospace;'
                    f'letter-spacing:0.06em;background:{tag_bg};padding:3px 10px;border-radius:var(--radius-sharp);'
                    f'border:1px solid {tag_border};">{tag_label}</span>'
                    f'</div>'
                    f'<div class="attention-card-v2-meta">'
                    f'<span style="font-family:JetBrains Mono,monospace;">{rel["item_count"]}</span> rules'
                    f'<span style="color:var(--border-strong);">&middot;</span>'
                    f'{rel.get("created_by","?")}'
                    f'<span style="color:var(--border-strong);">&middot;</span>'
                    f'<span style="font-family:JetBrains Mono,monospace;">{age}</span>'
                    f'</div>'
                    f'</div>',
                    unsafe_allow_html=True)
                if st.button(f"Open v{rel['version']}", key=f"attn_{rel['id']}"):
                    nav_to("release_detail", release_id=rel["id"])

        # -- Awaiting Commit Queue (normal pending) --
        if normal_pending:
            st.markdown(f'<div class="sec">Awaiting Commit ({len(normal_pending)})</div>', unsafe_allow_html=True)
            for rel in normal_pending:
                t_badge = type_badge(rel["release_type"])
                age = relative_time(rel["created_at"])
                st.markdown(
                    f'<div class="attention-card-v2">'
                    f'<div class="attention-card-v2-header">'
                    f'<div style="display:flex;align-items:center;gap:10px;">'
                    f'<b style="color:var(--text-primary);font-family:JetBrains Mono,monospace;font-size:0.95rem;">v{rel["version"]}</b>'
                    f'{t_badge}'
                    f'</div>'
                    f'<span style="color:var(--amber-accent);font-size:0.62rem;font-weight:700;font-family:JetBrains Mono,monospace;'
                    f'letter-spacing:0.06em;background:rgba(234,179,8,0.06);padding:3px 10px;border-radius:var(--radius-sharp);'
                    f'border:1px solid rgba(234,179,8,0.15);">AWAITING COMMIT</span>'
                    f'</div>'
                    f'<div class="attention-card-v2-meta">'
                    f'<span style="font-family:JetBrains Mono,monospace;">{rel["item_count"]}</span> rules'
                    f'<span style="color:var(--border-strong);">&middot;</span>'
                    f'{rel.get("created_by","?")}'
                    f'<span style="color:var(--border-strong);">&middot;</span>'
                    f'<span style="font-family:JetBrains Mono,monospace;">{age}</span>'
                    f'</div>'
                    f'</div>',
                    unsafe_allow_html=True)
                if st.button(f"Open v{rel['version']}", key=f"pend_{rel['id']}"):
                    nav_to("release_detail", release_id=rel["id"])

        if not pending and not failed:
            st.markdown('<div class="sec">Awaiting Commit</div>', unsafe_allow_html=True)
            st.markdown(
                '<div style="color:var(--text-dim);font-size:0.78rem;padding:16px 0;text-align:center;">'
                '<span style="font-family:JetBrains Mono,monospace;color:var(--purple-accent);opacity:0.4;">&#8226;</span>'
                'all releases committed — no action required</div>', unsafe_allow_html=True)

        # -- Recent Hot Fixes --
        if hotfixes:
            recent_hf = hotfixes[:3]
            st.markdown(f'<div class="sec">Recent Hot Fixes ({len(hotfixes)})</div>', unsafe_allow_html=True)
            for rel in recent_hf:
                s_badge = status_badge(rel["status"], rel)
                st.markdown(
                    f'<div class="card card-accent-hotfix" style="display:flex;align-items:center;justify-content:space-between;">'
                    f'<div>'
                    f'<b style="color:var(--text-primary);font-family:JetBrains Mono,monospace;">v{rel["version"]}</b>'
                    f'&nbsp;&nbsp;{s_badge}'
                    f'&nbsp;&nbsp;<span style="color:var(--text-secondary);font-size:0.78rem;">{rel["item_count"]} rules</span>'
                    f'</div>'
                    f'<span style="color:var(--text-dim);font-size:0.7rem;font-family:JetBrains Mono,monospace;">{relative_time(rel["created_at"])}</span>'
                    f'</div>', unsafe_allow_html=True)

    with col_right:
        # -- Recent Activity Strip (v2) --
        st.markdown('<div class="sec">Recent Activity</div>', unsafe_allow_html=True)
        ar = api_get("/api/history/audit?limit=8")
        if ar.ok:
            audit_entries = ar.json()
            if not audit_entries:
                st.markdown(
                    '<div style="color:var(--text-dim);font-size:0.78rem;padding:16px 0;text-align:center;">'
                    '<span style="font-family:JetBrains Mono,monospace;color:var(--purple-accent);opacity:0.4;">&#8226;</span>'
                    'no recent activity</div>', unsafe_allow_html=True)
            for entry in audit_entries:
                action = entry["action"].replace("_", " ")
                actor = entry.get("actor", "?")
                ts = relative_time(entry["created_at"])
                dot_color, icon_svg = audit_event_style(entry["action"])
                st.markdown(
                    f'<div class="activity-item-v2">'
                    f'<span style="width:24px;height:24px;border-radius:var(--radius-sharp);display:inline-flex;align-items:center;justify-content:center;flex-shrink:0;'
                    f'background:color-mix(in srgb, {dot_color} 12%, transparent);color:{dot_color};">'
                    f'<span style="width:12px;height:12px;display:inline-flex;">{icon_svg}</span></span>'
                    f'<div style="flex:1;min-width:0;">'
                    f'<div style="color:var(--text-secondary);font-size:0.78rem;"><b style="color:var(--text-primary);">{actor}</b> {action}</div>'
                    f'<div style="color:var(--text-dim);font-size:0.65rem;font-family:JetBrains Mono,monospace;margin-top:2px;">{ts}</div>'
                    f'</div>'
                    f'</div>', unsafe_allow_html=True)

    # -- All Releases --
    st.markdown('<div class="sec">All Releases</div>', unsafe_allow_html=True)

    fc1, fc2, fc3 = st.columns(3)
    with fc1:
        f_status = st.selectbox("Status", ["All Statuses", "Awaiting Commit", "Published", "Draft", "Failed"],
                                key="dash_f_status")
    with fc2:
        f_type = st.selectbox("Type", ["All Types", "Sprint", "Hot Fix"],
                              key="dash_f_type")
    with fc3:
        f_search = st.text_input("Search", key="dash_search",
                                 placeholder="Filter by version...")

    filtered = releases
    if f_status == "Awaiting Commit":
        filtered = [x for x in filtered if x["status"] == "pending_publish"]
    elif f_status == "Published":
        filtered = [x for x in filtered if x["status"] == "published"]
    elif f_status == "Draft":
        filtered = [x for x in filtered if x["status"] == "draft"]
    elif f_status == "Failed":
        filtered = [x for x in filtered if x["status"] == "failed"]
    if f_type == "Sprint":
        filtered = [x for x in filtered if x["release_type"] == "sprint"]
    elif f_type == "Hot Fix":
        filtered = [x for x in filtered if x["release_type"] == "hot_fix"]
    if f_search:
        filtered = [x for x in filtered if f_search.lower() in x["version"].lower()]

    if not filtered:
        st.markdown(
            '<div class="empty-state">'
            '<div class="empty-state-title">No releases match your filters</div>'
            '<div class="empty-state-sub">Try changing the status or type filter above</div>'
            '</div>', unsafe_allow_html=True)
        return

    # Table header
    st.markdown(
        '<div class="release-table-header">'
        '<span style="flex:0 0 100px;">Version</span>'
        '<span style="flex:1;">Status / Type</span>'
        '<span style="flex:0 0 80px;text-align:right;">Rules</span>'
        '<span style="flex:0 0 100px;text-align:right;">Age</span>'
        '</div>', unsafe_allow_html=True)

    for rel in filtered:
        s_badge = status_badge(rel["status"], rel)
        t_badge = type_badge(rel["release_type"])
        jira = rel.get("jira_epic_key") or ""
        jira_html = f'<span style="font-family:JetBrains Mono,monospace;font-size:0.68rem;color:var(--text-dim);margin-left:6px;">{jira}</span>' if jira else ""
        accent_border = ("border-left:3px solid var(--amber-accent);" if rel["status"] == "pending_publish" else
            ("border-left:3px solid var(--orange-accent);" if rel["release_type"] == "hot_fix" else "border-left:3px solid transparent;"))

        col1, col2 = st.columns([6, 1])
        with col1:
            st.markdown(
                f'<div class="release-table-row" style="{accent_border}">'
                f'<span style="flex:0 0 100px;font-family:JetBrains Mono,monospace;font-weight:700;color:var(--text-primary);font-size:0.9rem;">v{rel["version"]}</span>'
                f'<span style="flex:1;display:flex;align-items:center;gap:6px;">{s_badge}{t_badge}{jira_html}</span>'
                f'<span style="flex:0 0 80px;text-align:right;font-family:JetBrains Mono,monospace;color:var(--text-secondary);font-size:0.82rem;">{rel["item_count"]}</span>'
                f'<span style="flex:0 0 100px;text-align:right;font-family:JetBrains Mono,monospace;color:var(--text-dim);font-size:0.72rem;">{relative_time(rel["created_at"])}</span>'
                f'</div>', unsafe_allow_html=True)
        with col2:
            if st.button("Open", key=f"v_{rel['id']}", use_container_width=True):
                nav_to("release_detail", release_id=rel["id"])


# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# Prepare New Release (Upload) — Engine-first workflow
# ---------------------------------------------------------------------------

# SVG icons for the engine picker
ICON_CPU = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><line x1="9" y1="1" x2="9" y2="4"/><line x1="15" y1="1" x2="15" y2="4"/><line x1="9" y1="20" x2="9" y2="23"/><line x1="15" y1="20" x2="15" y2="23"/><line x1="20" y1="9" x2="23" y2="9"/><line x1="20" y1="14" x2="23" y2="14"/><line x1="1" y1="9" x2="4" y2="9"/><line x1="1" y1="14" x2="4" y2="14"/></svg>'
ICON_NOTEBOOK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/></svg>'
ICON_PLAY = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="5 3 19 12 5 21 5 3"/></svg>'
ICON_UPLOAD_FILE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>'


def _get_engines() -> list[dict]:
    """Fetch engines from the public engines endpoint."""
    try:
        resp = api_get("/api/engines")
        if resp.ok:
            return resp.json()
    except Exception:
        pass
    return []


def _group_engines(engines: list[dict]) -> list[dict]:
    """
    Group engines for the picker UI.
    VPP and VFP share a card because they use the same YARA workflow.
    Returns a list of card-dicts: {label, engines, formats, ids}.
    """
    VPP_VFP = {"VPP", "VFP"}
    groups = []
    seen = set()
    vpp_vfp_engines = [e for e in engines if e["name"].upper() in VPP_VFP]
    other_engines = [e for e in engines if e["name"].upper() not in VPP_VFP]

    if vpp_vfp_engines:
        all_formats = sorted({f for e in vpp_vfp_engines for f in e.get("supported_formats", [])})
        groups.append({
            "label": " / ".join(e["name"] for e in vpp_vfp_engines),
            "description": " · ".join(
                e.get("description") or e["name"] for e in vpp_vfp_engines
            ),
            "engines": vpp_vfp_engines,
            "formats": all_formats,
            "ids": [e["id"] for e in vpp_vfp_engines],
        })
        for e in vpp_vfp_engines:
            seen.add(e["name"].upper())

    for e in other_engines:
        if e["name"].upper() in seen:
            continue
        groups.append({
            "label": e["name"],
            "description": e.get("description") or e["name"],
            "engines": [e],
            "formats": sorted(e.get("supported_formats", [])),
            "ids": [e["id"]],
        })
        seen.add(e["name"].upper())

    return groups


def _render_necroowl_guide():
    """Full NecroOwl hunting query guide rendered inside the BEP pipeline."""
    import os

    ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

    _ICON_BOOK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>'
    _ICON_LINK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg>'

    # ── Header ────────────────────────────────────────────────────────────────
    st.markdown(
        f'<div style="display:flex;align-items:center;gap:10px;margin-bottom:1rem;">'
        f'<span style="font-size:1.1rem;font-weight:700;color:var(--text-primary);">How to Create a Hunting Query in NecroOwl</span>'
        f'</div>',
        unsafe_allow_html=True,
    )

    if st.button("← Back to Validation", key="guide_back", type="secondary"):
        st.session_state["bep_show_guide"] = False
        st.rerun()

    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)

    # ── Introduction ──────────────────────────────────────────────────────────
    st.markdown(
        '<div style="background:#FFFFFF;border:1px solid #E5E7EB;border-radius:10px;padding:1.1rem 1.3rem;margin-bottom:1rem;">'
        '<div style="font-size:0.9rem;font-weight:700;color:var(--text-primary);margin-bottom:0.5rem;">Introduction</div>'
        '<div style="font-size:0.83rem;color:var(--text-secondary);line-height:1.6;">'
        'This guide explains how to create a query in NecroOwl and review the query results in the Observe system.<br><br>'
        '<b>Note:</b> Before accessing NecroOwl and starting to create queries, it is necessary to create a user account. '
        'To do this, send a request to the GSOC team lead for approval and user creation. '
        'Authorization for Observe is also required — request this from the GSOC team in advance.'
        '</div>'
        '</div>',
        unsafe_allow_html=True,
    )

    # ── Relevant Links ────────────────────────────────────────────────────────
    st.markdown(
        '<div style="font-size:0.88rem;font-weight:700;color:var(--text-primary);margin-bottom:0.5rem;">Relevant Links</div>',
        unsafe_allow_html=True,
    )
    lc, mc, rc = st.columns(3)
    for col, name, url, desc in [
        (lc, "NecroOwl", "https://necro-owl.cybereason.luminatesec.com/#/dashboard",
         "GSOC threat hunting platform"),
        (mc, "Observe — One-Off Hunting",
         "https://186687102227.observeinc.com/workspace/41049221/worksheet/Necro-Owl-Execution-Results-One-Off-Hunting-41876517",
         "Execution results worksheet"),
        (rc, "Official Confluence Guide",
         "https://cybereason.atlassian.net/wiki/spaces/SR/pages/31897092128/Creating+a+Hunting+Query+in+NecroOwl+and+Reviewing+Results+in+Observe",
         "Full documentation on Atlassian Confluence"),
    ]:
        with col:
            st.markdown(
                f'<a href="{url}" target="_blank" rel="noopener noreferrer" style="text-decoration:none;">'
                f'<div style="background:#FFFFFF;border:2px solid #E5E7EB;border-radius:10px;'
                f'padding:0.8rem 1rem;cursor:pointer;transition:border-color .15s;height:100%;" '
                f'onmouseover="this.style.borderColor=\'#7C3AED\'" onmouseout="this.style.borderColor=\'#E5E7EB\'">'
                f'<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:0.2rem;">'
                f'<span style="font-weight:700;font-size:0.88rem;color:#7C3AED;">{name}</span>'
                f'<span style="width:13px;height:13px;color:#9CA3AF;flex-shrink:0;display:inline-flex;">{_ICON_LINK}</span>'
                f'</div>'
                f'<div style="font-size:0.75rem;color:#6B7280;">{desc}</div>'
                f'</div></a>',
                unsafe_allow_html=True,
            )

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

    def _sec(num, title):
        st.markdown(
            f'<div style="background:rgba(124,58,237,0.07);border-left:3px solid #7C3AED;'
            f'border-radius:0 8px 8px 0;padding:0.55rem 1rem;margin:1.2rem 0 0.75rem 0;">'
            f'<span style="font-size:0.95rem;font-weight:700;color:#7C3AED;">{num}</span>'
            f'<span style="font-size:0.95rem;font-weight:700;color:var(--text-primary);margin-left:0.5rem;">{title}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )

    def _note(text):
        st.markdown(
            f'<div style="background:#FFF7ED;border:1px solid #FED7AA;border-radius:8px;'
            f'padding:0.6rem 0.9rem;font-size:0.82rem;color:#92400E;margin:0.6rem 0;">'
            f'<b>Note:</b> {text}</div>',
            unsafe_allow_html=True,
        )

    def _img(filename, caption=None):
        path = os.path.join(ASSETS, filename)
        if os.path.exists(path):
            st.image(path, caption=caption, use_container_width=True)

    def _code_block(code):
        st.markdown(
            f'<div style="background:#1E1E2E;border-radius:8px;padding:0.8rem 1.1rem;'
            f'font-family:JetBrains Mono,monospace;font-size:0.82rem;color:#CDD6F4;'
            f'margin:0.5rem 0;white-space:pre-wrap;word-break:break-all;">{code}</div>',
            unsafe_allow_html=True,
        )

    # ── Step 1 ────────────────────────────────────────────────────────────────
    _sec("Step 1 —", "Creating the Rule in the UI and Extracting the Payload")

    st.markdown(
        '<div style="font-size:0.83rem;color:var(--text-secondary);line-height:1.7;margin-bottom:0.6rem;">'
        'For this example, we will create a hunting query that searches for the creation of a user named '
        '"test" with the password "12345678":<br>'
        '<code style="background:#F3F4F6;padding:1px 6px;border-radius:4px;">Process name = "net.exe" &amp; Command line = "user test 12345678 /add"</code>'
        '</div>',
        unsafe_allow_html=True,
    )
    _img("guide_step1_ui.png", "The hunting query in the Cybereason UI")

    st.markdown(
        '<div style="font-size:0.83rem;color:var(--text-secondary);line-height:1.7;margin-top:0.75rem;">'
        'After creating the query in the UI, follow these steps to extract the payload:'
        '</div>',
        unsafe_allow_html=True,
    )

    for i, step_text in enumerate([
        'Open DevTools by pressing <b>F12</b>, change the search time range to the last 24 hours and click Search.',
        'Go to the <b>Network</b> tab.',
        'Under the Network tab, select <b>Fetch/XHR</b> to view browser requests.',
        'Find the request that starts with <code style="background:#F3F4F6;padding:1px 5px;border-radius:3px;">simple?page=0…</code> and click on it.',
        'A panel opens — click on the <b>Payload</b> tab.',
        'Click <b>View source</b> to see the original form of the Payload.',
        'Copy the Payload from the <b>View parsed</b> display.',
    ], 1):
        st.markdown(
            f'<div style="display:flex;gap:10px;margin:0.3rem 0;">'
            f'<span style="width:22px;height:22px;border-radius:50%;background:rgba(124,58,237,0.1);'
            f'color:#7C3AED;font-size:0.75rem;font-weight:700;flex-shrink:0;'
            f'display:inline-flex;align-items:center;justify-content:center;">{i}</span>'
            f'<span style="font-size:0.83rem;color:var(--text-secondary);line-height:1.55;">{step_text}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
    _img("guide_step1_devtools.png", "Example between 1-6 instructions")
    _img("guide_step1_payload.png", "Example of the 7th instruction")

    # ── Step 2 ────────────────────────────────────────────────────────────────
    _sec("Step 2 —", "Modifying and Adapting the Payload for Execution in NecroOwl")

    st.markdown(
        '<div style="font-size:0.83rem;color:var(--text-secondary);line-height:1.7;margin-bottom:0.6rem;">'
        'Adapt the payload for NecroOwl by replacing hardcoded epoch timestamps with dynamic variables, '
        'allowing the system to insert the correct times for each daily execution.'
        '</div>',
        unsafe_allow_html=True,
    )

    for i, step_text in enumerate([
        'Search for the time values in the query — they appear as epoch timestamps.',
        'Replace the <b>upper</b> time value with <code style="background:#F3F4F6;padding:1px 5px;border-radius:3px;">{{startTime}}</code> and the <b>lower</b> time value with <code style="background:#F3F4F6;padding:1px 5px;border-radius:3px;">{{endTime}}</code>.',
        'The query is now ready to be created in NecroOwl.',
    ], 1):
        st.markdown(
            f'<div style="display:flex;gap:10px;margin:0.3rem 0;">'
            f'<span style="width:22px;height:22px;border-radius:50%;background:rgba(124,58,237,0.1);'
            f'color:#7C3AED;font-size:0.75rem;font-weight:700;flex-shrink:0;'
            f'display:inline-flex;align-items:center;justify-content:center;">{i}</span>'
            f'<span style="font-size:0.83rem;color:var(--text-secondary);line-height:1.55;">{step_text}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
    # Step 2 images are narrow JSON snippets — center them at ~55% width
    _, mid, _ = st.columns([1, 3, 1])
    with mid:
        _img("guide_step2_before.png", "This fields will be change like the picture below")
        st.markdown("<div style='height:0.4rem'></div>", unsafe_allow_html=True)
        _img("guide_step2_after.png", "Change the epoch time to these values")

    # ── Step 3 ────────────────────────────────────────────────────────────────
    _sec("Step 3 —", "Creating the Query in NecroOwl")

    st.markdown(
        '<div style="font-size:0.83rem;color:var(--text-secondary);line-height:1.7;margin-bottom:0.75rem;">'
        'Fill in the NecroOwl query form with the following fields:'
        '</div>',
        unsafe_allow_html=True,
    )

    fields = [
        ("Name", 'e.g. <code style="background:#F3F4F6;padding:1px 5px;border-radius:3px;">test_creating_user_with_pass</code> — prefix with <b>test_</b> for one-time executions'),
        ("Description", '"This query was created by the security research team for testing"'),
        ("Research URL", "Link to the source/inspiration for the query"),
        ("Type", "Set to <b>Hunting</b>"),
        ("Enable / Testing", "Both ✅"),
        ("Target OS", "Usually <b>Windows</b>"),
        ("Actor Attribute / Tool Associate / MITRE fields", "Leave empty"),
        ("Timeout Seconds", "Leave as <b>600</b>"),
        ("Query Group", "<b>One_off_hunting</b>"),
        ("UI URL Path", 'Copy from the browser URL while the query is running in <b>All Data</b> — take the part starting from <code style="background:#F3F4F6;padding:1px 5px;border-radius:3px;">/#/</code> to the end, excluding the domain.'),
        ("API URL Path / Method / Rendered Query", "Leave as default"),
        ("Start time (Query Input)",
         'Default is one day (86,400 s). For 14 days: <code style="background:#F3F4F6;padding:1px 5px;border-radius:3px;">86400 × 14 = 1,209,600</code>.<br>'
         'Expression: <code style="background:#F3F4F6;padding:1px 5px;border-radius:3px;">{{ now | date: "%s" | minus: 1209600 | times: 1000 }}</code>'),
        ("End time (Query Input)",
         'Leave as: <code style="background:#F3F4F6;padding:1px 5px;border-radius:3px;">{{ now | date: "%s" | times: 1000 }}</code>'),
        ("Query", "Insert the modified payload from Step 2"),
    ]

    for field, desc in fields:
        st.markdown(
            f'<div style="display:flex;gap:10px;padding:0.4rem 0;border-bottom:1px solid #F3F4F6;">'
            f'<span style="font-size:0.82rem;font-weight:600;color:var(--text-primary);min-width:180px;flex-shrink:0;">{field}</span>'
            f'<span style="font-size:0.82rem;color:var(--text-secondary);line-height:1.55;">{desc}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )

    # ── Step 4 ────────────────────────────────────────────────────────────────
    _sec("Step 4 —", "Executing the Query")

    for i, step_text in enumerate([
        'Click on the <b>Queries</b> tab on the left side of the NecroOwl page.',
        'In the search bar, enter the name of the query you created.',
        'Once the query appears, click the <b>hand icon</b> at the far right of the row.',
        'Scroll down and click <b>Run Now</b>.',
        'After clicking Run Now, the <b>GUID</b> of the execution will be displayed.',
        'Save this GUID — you will use it in Step 5 to filter results.',
    ], 1):
        st.markdown(
            f'<div style="display:flex;gap:10px;margin:0.3rem 0;">'
            f'<span style="width:22px;height:22px;border-radius:50%;background:rgba(124,58,237,0.1);'
            f'color:#7C3AED;font-size:0.75rem;font-weight:700;flex-shrink:0;'
            f'display:inline-flex;align-items:center;justify-content:center;">{i}</span>'
            f'<span style="font-size:0.83rem;color:var(--text-secondary);line-height:1.55;">{step_text}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
    _img("guide_step4_queries.png", "Example between 1-3 instructions")
    _img("guide_step4_runnow.png", "Example of the 4th instruction")
    _img("guide_step4_guid.png", "Example of the 5th instruction")

    _note("Please allow approximately 10–15 minutes for the results to appear after running the query before proceeding to Step 5.")

    # ── Step 5 ────────────────────────────────────────────────────────────────
    _sec("Step 5 —", "Checking the Query Results in Observe")

    st.markdown(
        '<div style="font-size:0.83rem;color:var(--text-secondary);line-height:1.7;margin-bottom:0.6rem;">'
        'Open Observe — the page is already set up. Filter the results by the GUID from Step 4 by entering the following at the bottom of the editor:'
        '</div>',
        unsafe_allow_html=True,
    )
    _code_block('filter query_uuid = "&lt;guid_from_previous_step&gt;"')
    st.markdown(
        '<div style="font-size:0.83rem;color:var(--text-secondary);line-height:1.7;margin:0.5rem 0;">Example:</div>',
        unsafe_allow_html=True,
    )
    _code_block('filter query_uuid = "dc606500-a031-40c8-9436-d2befe6997f1"')

    _img("guide_step5_observe.png", "Showing of filter and Run button in the Observe text editor")

    st.markdown(
        '<div style="font-size:0.83rem;color:var(--text-secondary);line-height:1.7;margin-top:0.5rem;">'
        'Then click <b>Run</b> at the top left of the page and the results will appear.'
        '</div>',
        unsafe_allow_html=True,
    )

    _note("Please make sure to <b>delete the query from NecroOwl</b> once you have finished.")

    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
    if st.button("← Back to Validation", key="guide_back_bottom", type="secondary"):
        st.session_state["bep_show_guide"] = False
        st.rerun()


def upload_page():
    page_header("Prepare New Release", "// upload, parse, configure, prepare")

    # ── Wizard state ──────────────────────────────────────────────────────────
    # Steps: "pick_engine" → "upload_rules" → "run_notebook" → "configure" → done
    step = st.session_state.get("release_step", "pick_engine")
    sel_group = st.session_state.get("release_engine_group")  # dict from _group_engines
    # is_fileless must be available in all steps (not just upload_rules)
    is_fileless = bool(sel_group and any(
        e["name"].upper() == "FILELESS" for e in sel_group.get("engines", [])
    ))

    # ── Step 1: Engine picker ─────────────────────────────────────────────────
    if step == "pick_engine":
        st.markdown(build_stepper([
            ("Select Engine", "active"),
            ("Upload Rules", "upcoming"),
            ("Run Automation", "upcoming"),
            ("Configure & Prepare", "upcoming"),
        ]), unsafe_allow_html=True)

        engines = _get_engines()
        if not engines:
            st.warning("No engines configured yet. Ask your admin to add engines in the Admin tab.")
            return

        groups = _group_engines(engines)

        st.markdown(
            '<p style="color:var(--text-secondary);font-size:0.93rem;margin:0.5rem 0 1.25rem;">Select the detection engine you are preparing a release for.</p>',
            unsafe_allow_html=True,
        )

        # Render engine cards in columns (max 3 per row)
        cols = st.columns(min(len(groups), 3), gap="medium")
        for idx, group in enumerate(groups):
            col = cols[idx % min(len(groups), 3)]
            with col:
                fmt_badges = "".join(
                    f'<span style="background:var(--sprint-bg);color:var(--sprint-accent);border:1px solid var(--sprint-border);'
                    f'border-radius:4px;padding:2px 8px;font-size:0.73rem;font-weight:600;font-family:JetBrains Mono,monospace;'
                    f'text-transform:uppercase;margin-right:4px;">{f}</span>'
                    for f in group["formats"]
                )
                st.markdown(
                    f'<div style="background:#FFFFFF;border:2px solid var(--border-default);border-radius:12px;'
                    f'padding:1.25rem 1.25rem 1rem;cursor:pointer;transition:border-color .15s,box-shadow .15s;'
                    f'box-shadow:var(--shadow-card);">'
                    f'<div style="display:flex;align-items:center;gap:10px;margin-bottom:0.5rem;">'
                    f'<span style="color:var(--purple-accent);width:22px;height:22px;display:inline-flex;">{ICON_CPU}</span>'
                    f'<span style="font-weight:700;font-size:1.05rem;color:var(--text-primary);">{group["label"]}</span>'
                    f'</div>'
                    f'<div style="color:var(--text-muted);font-size:0.82rem;margin-bottom:0.75rem;min-height:2em;">{group["description"]}</div>'
                    f'<div style="display:flex;flex-wrap:wrap;gap:4px;">{fmt_badges}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                if st.button(f"Select {group['label']}", key=f"pick_{idx}", use_container_width=True, type="primary"):
                    st.session_state["release_engine_group"] = group
                    st.session_state["release_step"] = "upload_rules"
                    st.session_state.pop("parse_result", None)
                    st.session_state.pop("release_notebook_bytes", None)
                    st.session_state.pop("release_notebook_name", None)
                    st.session_state.pop("release_run_id", None)
                    st.rerun()
        return

    # ── BEP engine detection ──────────────────────────────────────────────────
    def _is_bep(sg) -> bool:
        if not sg:
            return False
        return sg.get("label") == "BEP" or sg.get("formats") == ["sigma"]

    is_bep = _is_bep(sel_group)

    # ── Back button helper ────────────────────────────────────────────────────
    def _back(to_step: str):
        st.session_state["release_step"] = to_step
        if to_step == "pick_engine":
            st.session_state.pop("release_engine_group", None)
            st.session_state.pop("parse_result", None)
        if to_step == "upload_rules":
            for k in ("release_bep_sigma_passed", "release_bep_fp_result",
                      "release_bep_git_done", "release_bep_release_done",
                      "bep_show_guide"):
                st.session_state.pop(k, None)
        st.rerun()

    # ── Step 2: Upload Rules ──────────────────────────────────────────────────
    if step == "upload_rules":
        has_parsed = st.session_state.get("parse_result") is not None

        st.markdown(build_stepper([
            ("Select Engine", "done"),
            ("Upload Rules", "active"),
            ("Run Automation", "upcoming"),
            ("Configure & Prepare", "upcoming"),
        ]), unsafe_allow_html=True)

        st.markdown(
            f'<div style="background:var(--purple-bg);border:1px solid var(--purple-border);border-radius:8px;'
            f'padding:0.6rem 1rem;margin-bottom:1rem;display:flex;align-items:center;gap:8px;">'
            f'<span style="color:var(--purple-accent);width:18px;height:18px;display:inline-flex;">{ICON_CPU}</span>'
            f'<span style="color:var(--text-secondary);font-size:0.88rem;">Engine: '
            f'<b style="color:var(--purple-accent);">{sel_group["label"]}</b> — '
            f'accepted formats: {", ".join(f"<code>{f}</code>" for f in sel_group["formats"])}</span>'
            f'</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            f'<div class="trust-banner">'
            f'<span class="trust-icon" style="color:var(--amber-accent);display:inline-flex;">{ICON_LOCK}</span>'
            f'<div>This workflow prepares a release package. It does <b>not</b> commit or push to Git. '
            f'After preparation, you will receive instructions to run git commands yourself.</div>'
            f'</div>', unsafe_allow_html=True,
        )

        # ── Fileless-specific pre-flight config ───────────────────────────────
        if is_fileless:
            fl_cfg = st.session_state.get("fileless_config", {})

            st.markdown(
                f'<div style="background:#FFFFFF;border:1px solid var(--border-default);'
                f'border-radius:10px;padding:1.25rem 1.4rem;margin-bottom:1.25rem;">'
                f'<div style="display:flex;align-items:center;gap:8px;margin-bottom:1rem;">'
                f'<span style="color:var(--purple-accent);width:18px;height:18px;display:inline-flex;">{ICON_NOTEBOOK}</span>'
                f'<span style="font-weight:700;font-size:0.97rem;color:var(--text-primary);">Fileless Automation — Required Inputs</span>'
                f'<span style="background:var(--sprint-bg);color:var(--sprint-accent);border:1px solid var(--sprint-border);'
                f'border-radius:4px;padding:1px 8px;font-size:0.72rem;font-weight:600;margin-left:4px;">9-phase pipeline</span>'
                f'</div>'
                f'<div style="font-size:0.83rem;color:var(--text-muted);line-height:1.6;">'
                f'Fill in all required fields before running the notebook. These values will be injected as environment variables into the notebook kernel.'
                f'</div></div>',
                unsafe_allow_html=True,
            )

            # ── Section 1: Notebook ───────────────────────────────────────────
            st.markdown(
                '<div style="font-weight:700;font-size:0.85rem;color:var(--purple-accent);'
                'text-transform:uppercase;letter-spacing:0.06em;margin:0.25rem 0 0.5rem;">Notebook</div>',
                unsafe_allow_html=True,
            )

            import os as _os2
            _BUNDLED_NB = _os2.path.join(
                _os2.path.dirname(_os2.path.dirname(_os2.path.abspath(__file__))),
                "adv_fileless_automation.ipynb",
            )
            _has_bundled = _os2.path.isfile(_BUNDLED_NB)

            # If no custom notebook uploaded yet, show bundled as auto-selected
            _existing_nbs = fl_cfg.get("nb_files", [])
            _override_nb = st.session_state.get("fl_nb_override_mode", False)

            if _has_bundled and not _override_nb:
                _bundled_kb = _os2.path.getsize(_BUNDLED_NB) / 1024
                st.markdown(
                    f'<div style="background:#F0FDF4;border:1px solid #BBF7D0;border-radius:8px;'
                    f'padding:0.65rem 1rem;margin-bottom:0.4rem;display:flex;align-items:center;gap:10px;">'
                    f'<span style="color:#16A34A;font-size:1.1rem;flex-shrink:0;">✓</span>'
                    f'<div style="flex:1;min-width:0;">'
                    f'<span style="font-weight:600;color:#15803D;font-size:0.87rem;">Bundled automation selected</span>'
                    f'<span style="font-family:JetBrains Mono,monospace;font-size:0.81rem;color:var(--text-primary);'
                    f'margin-left:10px;">adv_fileless_automation.ipynb</span>'
                    f'<span style="background:#DCFCE7;color:#166534;border:1px solid #BBF7D0;'
                    f'border-radius:4px;padding:1px 7px;font-size:0.72rem;font-weight:600;margin-left:6px;">'
                    f'{_bundled_kb:.0f} KB</span>'
                    f'</div></div>',
                    unsafe_allow_html=True,
                )
                # Clear any previously stored nb_files so Step 3 uses bundled
                st.session_state.setdefault("fileless_config", {})["nb_files"] = []
                if st.checkbox("Upload a different notebook instead", key="fl_nb_override_mode",
                               help="Replace the bundled automation with your own .ipynb file(s)"):
                    st.rerun()
                nb_files_fileless = None
            else:
                if _override_nb:
                    st.markdown(
                        '<div style="font-size:0.82rem;color:var(--text-muted);margin-bottom:0.3rem;">'
                        'Uploading a custom notebook. '
                        '<i>Uncheck "Upload a different notebook" to go back to the bundled automation.</i>'
                        '</div>',
                        unsafe_allow_html=True,
                    )
                    if not st.checkbox("Upload a different notebook instead", value=True,
                                       key="fl_nb_override_mode"):
                        st.rerun()
                nb_files_fileless = st.file_uploader(
                    "Automation notebook(s) (.ipynb)",
                    type=["ipynb"],
                    accept_multiple_files=True,
                    key="fl_nb_upload",
                    help="Upload the Fileless automation notebook. You can upload multiple — they run in order.",
                )
                if nb_files_fileless:
                    st.session_state.setdefault("fileless_config", {})["nb_files"] = [
                        (f.name, f.getvalue()) for f in nb_files_fileless
                    ]

            # ── Hardcoded defaults from adv_fileless_automation.ipynb ─────────
            _DEFAULTS = {
                "gh_repo": "https://github.com/cybereason-labs/Security-Content-Fileless",
                "gh_branch": "Core",
                "benign_dir": "/tmp/hub_fileless/benign_ps",
                "content_dir": "/tmp/hub_fileless/github_content/Powershell Content",
                "clone_dir": "/tmp/hub_fileless",
                "output_dir": "/tmp/hub_fileless/downloads",
            }

            # Safety banner — no git push/commit
            st.markdown(
                '<div style="background:#F0FDF4;border:1px solid #BBF7D0;border-radius:8px;'
                'padding:0.55rem 0.9rem;margin-bottom:1rem;display:flex;align-items:center;gap:8px;">'
                '<span style="color:#16A34A;font-size:0.85rem;">&#x1f6e1;</span>'
                '<span style="font-size:0.82rem;color:#166534;">'
                '<b>Safe mode:</b> The automation will <b>clone</b> the repo (read-only) but will '
                '<b>never push or commit</b> anything to git. You handle git operations manually afterwards.'
                '</span></div>',
                unsafe_allow_html=True,
            )

            # Helper: render a field with a "Reset to default" button
            def _field_with_reset(label, key, default, cfg_key, field_type="text",
                                  help_text="", placeholder="", password=False):
                """Render a text_input with an inline reset-to-default button."""
                reset_key = f"fl_reset_{key}"
                current = fl_cfg.get(cfg_key, default)
                col_f, col_r = st.columns([6, 1])
                with col_f:
                    val = st.text_input(
                        label,
                        value=current,
                        type="password" if password else "default",
                        key=key,
                        help=help_text,
                        placeholder=placeholder or default,
                    )
                with col_r:
                    st.markdown('<div style="height:1.75rem"></div>', unsafe_allow_html=True)
                    if st.button("Reset", key=reset_key, use_container_width=True,
                                 help=f"Reset to: {default[:50]}{'…' if len(default)>50 else ''}"):
                        st.session_state[key] = default
                        st.rerun()
                return val

            # ── Section 2: API Keys ───────────────────────────────────────────
            st.markdown(
                '<div style="font-weight:700;font-size:0.85rem;color:var(--purple-accent);'
                'text-transform:uppercase;letter-spacing:0.06em;margin:1rem 0 0.5rem;">API Keys</div>',
                unsafe_allow_html=True,
            )
            col_vt, col_gh = st.columns(2)
            with col_vt:
                vt_key = st.text_input(
                    "VirusTotal API Key",
                    value=fl_cfg.get("vt_api_key", st.session_state.get("vt_api_key", "")),
                    type="password",
                    key="fl_vt_key",
                    help="Used in Phase 1 to fetch .ps1 files from VirusTotal",
                    placeholder="Your VT API key…",
                )
            with col_gh:
                gh_token = st.text_input(
                    "GitHub Token",
                    value=fl_cfg.get("gh_token", ""),
                    type="password",
                    key="fl_gh_token",
                    help="Used to clone the Fileless GitHub repo (read-only clone, never pushes)",
                    placeholder="ghp_xxxxxxxxxxxx",
                )

            # ── Section 2b: VirusTotal Query ──────────────────────────────────
            st.markdown(
                '<div style="font-weight:700;font-size:0.85rem;color:var(--purple-accent);'
                'text-transform:uppercase;letter-spacing:0.06em;margin:1rem 0 0.5rem;">VirusTotal Query</div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                '<div style="font-size:0.82rem;color:var(--text-muted);margin-bottom:0.75rem;line-height:1.6;">'
                'The query searches VT for PowerShell files containing <code>function Invoke-</code>. '
                'The only value you normally change is the <b>date</b> — the rest is hardcoded. '
                'You can also override the full query if needed.'
                '</div>',
                unsafe_allow_html=True,
            )

            from datetime import date as _date, timedelta as _timedelta
            _default_date = fl_cfg.get("vt_query_date") or (_date.today() - _timedelta(days=30)).strftime("%Y-%m-%d")
            _base_query_template = 'content:"function Invoke-" type:powershell p:10+ fs:{date}+ size:200kb-'

            col_date, col_test = st.columns([2, 1])
            with col_date:
                vt_query_date = st.date_input(
                    "From date (fs: filter)",
                    value=_date.fromisoformat(_default_date),
                    key="fl_vt_date",
                    help="The 'fs:' (first submission) date filter. Files submitted to VT on or after this date.",
                    min_value=_date(2020, 1, 1),
                    max_value=_date.today(),
                )
            _built_query = _base_query_template.format(date=vt_query_date.strftime("%Y-%m-%d"))

            # Live preview of the built query
            st.markdown(
                f'<div style="background:#F8F7FF;border:1px solid var(--purple-border);border-radius:8px;'
                f'padding:0.55rem 0.9rem;margin:0.5rem 0;display:flex;align-items:center;gap:8px;">'
                f'<span style="font-size:0.75rem;font-weight:600;color:var(--text-dim);white-space:nowrap;">Built query:</span>'
                f'<code style="font-size:0.78rem;color:var(--sprint-accent);flex:1;word-break:break-all;">{_built_query}</code>'
                f'</div>',
                unsafe_allow_html=True,
            )

            # Full query override
            vt_query_override = st.text_input(
                "Override full query (optional)",
                value=fl_cfg.get("vt_query_override", ""),
                key="fl_vt_query_override",
                placeholder="Leave blank to use the built query above, or paste a custom VT query here",
                help="If filled, this completely replaces the built query. Useful for one-off custom searches.",
            )
            _final_vt_query = vt_query_override.strip() if vt_query_override.strip() else _built_query

            # ── Test Query button ──────────────────────────────────────────────
            with col_test:
                st.markdown('<div style="height:1.75rem"></div>', unsafe_allow_html=True)
                test_query_btn = st.button(
                    "Test Query",
                    key="fl_test_vt_query",
                    use_container_width=True,
                    help="Run the query against VT and show a preview of matches",
                    disabled=not vt_key,
                )

            if test_query_btn and vt_key:
                import time as _time
                _MAX_RETRIES = 4
                _RETRY_DELAYS = [2, 5, 10, 20]  # seconds between retries
                _vt_result = None
                with st.spinner("Querying VirusTotal…"):
                    for _attempt in range(_MAX_RETRIES):
                        try:
                            _vt_resp = requests.get(
                                "https://www.virustotal.com/api/v3/intelligence/search",
                                headers={"x-apikey": vt_key},
                                params={"query": _final_vt_query, "limit": 20},
                                timeout=20,
                            )
                            if _vt_resp.status_code == 200:
                                _vt_data = _vt_resp.json()
                                _vt_items = _vt_data.get("data", [])
                                _vt_meta = _vt_data.get("meta", {})
                                _vt_total = _vt_meta.get("total_hits", len(_vt_items))
                                _vt_result = {
                                    "ok": True,
                                    "total": _vt_total,
                                    "items": _vt_items[:10],
                                    "query": _final_vt_query,
                                }
                                break
                            elif _vt_resp.status_code == 429:
                                # Rate limited — wait and retry
                                _retry_after = int(_vt_resp.headers.get("Retry-After", _RETRY_DELAYS[_attempt]))
                                if _attempt < _MAX_RETRIES - 1:
                                    _time.sleep(_retry_after)
                                    continue
                                else:
                                    _vt_result = {"ok": False, "error": "VT rate limit (429) — please wait 60 seconds and try again. Your key may have a low Intelligence Search quota."}
                            elif _vt_resp.status_code == 401:
                                _vt_result = {"ok": False, "error": "Invalid API key (401) — check your VT key"}
                                break
                            elif _vt_resp.status_code == 403:
                                _vt_result = {"ok": False, "error": "API key lacks VT Intelligence access (403) — Intelligence Search requires a premium VT subscription"}
                                break
                            else:
                                _vt_result = {"ok": False, "error": f"VT returned HTTP {_vt_resp.status_code}: {_vt_resp.text[:200]}"}
                                break
                        except Exception as _e:
                            _vt_result = {"ok": False, "error": str(_e)}
                            break
                st.session_state["fl_vt_test_result"] = _vt_result
                st.rerun()

            _vt_test = st.session_state.get("fl_vt_test_result")
            if _vt_test:
                if _vt_test.get("ok"):
                    _total = _vt_test["total"]
                    _items = _vt_test["items"]
                    _color = "var(--green-accent)" if _total > 0 else "var(--amber-accent)"
                    st.markdown(
                        f'<div style="background:#F0FDF4;border:1px solid #BBF7D0;border-radius:8px;'
                        f'padding:0.75rem 1rem;margin:0.5rem 0;">'
                        f'<div style="display:flex;align-items:center;gap:8px;margin-bottom:{"0.5rem" if _items else "0"}">'
                        f'<span style="color:{_color};font-weight:700;font-size:1.1rem;">{_total:,}</span>'
                        f'<span style="color:#166534;font-size:0.85rem;">files matched</span>'
                        f'<span style="margin-left:auto;font-size:0.75rem;color:#6B7280;font-family:JetBrains Mono,monospace;">'
                        f'{_vt_test["query"][:60]}{"…" if len(_vt_test["query"]) > 60 else ""}</span>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
                    if _items:
                        rows = ""
                        for item in _items[:10]:
                            attrs = item.get("attributes", {})
                            fname = attrs.get("meaningful_name") or attrs.get("name") or item.get("id", "unknown")
                            size = attrs.get("size", 0)
                            size_kb = f"{size/1024:.1f} KB" if size else "—"
                            detections = attrs.get("last_analysis_stats", {})
                            malicious = detections.get("malicious", 0)
                            total_av = sum(detections.values()) if detections else 0
                            det_color = "var(--red-accent)" if malicious > 5 else ("var(--amber-accent)" if malicious > 0 else "var(--green-accent)")
                            rows += (
                                f'<tr>'
                                f'<td style="padding:6px 10px;font-size:0.78rem;color:var(--text-primary);'
                                f'font-family:JetBrains Mono,monospace;max-width:300px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">'
                                f'{fname}</td>'
                                f'<td style="padding:6px 10px;font-size:0.78rem;color:var(--text-muted);text-align:right;">{size_kb}</td>'
                                f'<td style="padding:6px 10px;font-size:0.78rem;font-weight:600;color:{det_color};text-align:right;">'
                                f'{malicious}/{total_av}</td>'
                                f'</tr>'
                            )
                        st.markdown(
                            f'<table style="width:100%;border-collapse:collapse;margin-top:0.25rem;">'
                            f'<thead><tr style="background:rgba(99,102,241,0.06);">'
                            f'<th style="padding:6px 10px;font-size:0.72rem;color:var(--text-muted);text-align:left;font-weight:600;text-transform:uppercase;letter-spacing:0.05em;">Filename</th>'
                            f'<th style="padding:6px 10px;font-size:0.72rem;color:var(--text-muted);text-align:right;font-weight:600;text-transform:uppercase;letter-spacing:0.05em;">Size</th>'
                            f'<th style="padding:6px 10px;font-size:0.72rem;color:var(--text-muted);text-align:right;font-weight:600;text-transform:uppercase;letter-spacing:0.05em;">Detections</th>'
                            f'</tr></thead>'
                            f'<tbody>{rows}</tbody>'
                            f'</table></div>',
                            unsafe_allow_html=True,
                        )
                    else:
                        st.markdown('</div>', unsafe_allow_html=True)
                else:
                    _err_msg = _vt_test['error']
                    _is_429 = "429" in _err_msg
                    _is_403 = "403" in _err_msg
                    if _is_429:
                        st.markdown(
                            '<div style="background:#FEF3C7;border:1px solid #FCD34D;border-radius:8px;padding:0.75rem 1rem;">'
                            '<b style="color:#92400E;">Rate limited by VirusTotal (429)</b><br>'
                            '<span style="font-size:0.83rem;color:#78350F;">'
                            'VT Intelligence Search has a strict per-minute quota. '
                            'The query is correct — wait ~60 seconds and try again. '
                            'If this keeps happening, your API key may have a low Intelligence Search allowance.'
                            '</span></div>',
                            unsafe_allow_html=True,
                        )
                    elif _is_403:
                        st.markdown(
                            '<div style="background:#FEF2F2;border:1px solid #FECACA;border-radius:8px;padding:0.75rem 1rem;">'
                            '<b style="color:#991B1B;">Intelligence Search not available (403)</b><br>'
                            '<span style="font-size:0.83rem;color:#7F1D1D;">'
                            'VT Intelligence Search requires a VirusTotal Premium / Enterprise subscription. '
                            'Your current API key does not have access to this feature. '
                            'The query will still be passed to the automation notebook.'
                            '</span></div>',
                            unsafe_allow_html=True,
                        )
                    else:
                        st.error(f"Query failed: {_err_msg}")

            # ── Section 3: Repository ─────────────────────────────────────────
            st.markdown(
                '<div style="font-weight:700;font-size:0.85rem;color:var(--purple-accent);'
                'text-transform:uppercase;letter-spacing:0.06em;margin:1rem 0 0.5rem;">Repository '
                '<span style="font-weight:400;font-size:0.75rem;color:var(--text-muted);text-transform:none;">'
                '(cloned read-only — no push)</span></div>',
                unsafe_allow_html=True,
            )
            gh_repo = _field_with_reset(
                "GitHub Repo URL", "fl_gh_repo",
                default=_DEFAULTS["gh_repo"], cfg_key="gh_repo",
                help_text="Fileless content repo to clone. The automation reads YARA content from here.",
            )
            gh_branch = _field_with_reset(
                "Branch", "fl_gh_branch",
                default=_DEFAULTS["gh_branch"], cfg_key="gh_branch",
                help_text="Branch to clone (default: Core).",
            )

            # ── Section 4: Directories ────────────────────────────────────────
            st.markdown(
                '<div style="font-weight:700;font-size:0.85rem;color:var(--purple-accent);'
                'text-transform:uppercase;letter-spacing:0.06em;margin:1rem 0 0.5rem;">Directories '
                '<span style="font-weight:400;font-size:0.75rem;color:var(--text-muted);text-transform:none;">'
                '(on the server running the Hub)</span></div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                '<div style="font-size:0.8rem;color:var(--text-muted);margin-bottom:0.5rem;">'
                'These paths are on the <b>server</b> where the backend runs. '
                'Defaults point to <code>/tmp/hub_fileless/</code> which the automation creates automatically. '
                'Press <b>Reset</b> to restore the default.'
                '</div>',
                unsafe_allow_html=True,
            )
            benign_dir = _field_with_reset(
                "Benign Samples Directory", "fl_benign_dir",
                default=_DEFAULTS["benign_dir"], cfg_key="benign_dir",
                help_text="Clean PowerShell files for FP validation (Phases 5-6). Default: /tmp/hub_fileless/benign_ps",
            )
            content_dir = _field_with_reset(
                "Cybereason Content Directory", "fl_content_dir",
                default=_DEFAULTS["content_dir"], cfg_key="content_dir",
                help_text="Path where the cloned Fileless repo's Powershell Content lives (Phase 9 precompile).",
            )

            # ── Section 5: Supplemental files ────────────────────────────────
            st.markdown(
                '<div style="font-weight:700;font-size:0.85rem;color:var(--purple-accent);'
                'text-transform:uppercase;letter-spacing:0.06em;margin:1rem 0 0.5rem;">'
                '.NET Namespaces Folder</div>',
                unsafe_allow_html=True,
            )
            st.markdown(
                '<div style="font-size:0.82rem;color:var(--text-muted);margin-bottom:0.5rem;">'
                'The <code>.NET Namespaces And Powershell Functions</code> folder cannot be auto-downloaded. '
                'Zip it and upload here — it will be extracted into the notebook working directory.'
                '</div>',
                unsafe_allow_html=True,
            )
            dotnet_zip = st.file_uploader(
                ".NET Namespaces folder (.zip)",
                type=["zip"],
                key="fl_dotnet_zip",
                help="Zip the '.NET Namespaces And Powershell Functions' folder and upload it here",
            )
            if dotnet_zip:
                st.session_state.setdefault("fileless_config", {})["dotnet_zip"] = (
                    dotnet_zip.name, dotnet_zip.getvalue()
                )

            # ── Section 6: Optional PowerShell function list ──────────────────
            st.markdown(
                '<div style="font-weight:700;font-size:0.85rem;color:var(--purple-accent);'
                'text-transform:uppercase;letter-spacing:0.06em;margin:1rem 0 0.5rem;">'
                'User-Provided PowerShell Functions <span style="font-weight:400;color:var(--text-dim);'
                'text-transform:none;letter-spacing:0;">(optional)</span></div>',
                unsafe_allow_html=True,
            )
            ps_functions = st.text_area(
                "PowerShell function names",
                value=fl_cfg.get("ps_functions", ""),
                key="fl_ps_functions",
                height=100,
                help="One function name per line. These are added alongside VirusTotal-sourced functions in Phase 2.",
                placeholder="Invoke-Mimikatz\nInvoke-BloodHound\nInvoke-ReflectivePEInjection",
                label_visibility="collapsed",
            )

            # ── Save config to session state ──────────────────────────────────
            fileless_config_ready = bool(vt_key and gh_token and gh_repo and benign_dir and content_dir)
            st.session_state["fileless_config"] = {
                "vt_api_key": vt_key,
                "vt_query_date": vt_query_date.strftime("%Y-%m-%d"),
                "vt_query_override": vt_query_override,
                "vt_final_query": _final_vt_query,
                "gh_token": gh_token,
                "gh_repo": gh_repo,
                "gh_branch": gh_branch or _DEFAULTS["gh_branch"],
                "benign_dir": benign_dir or _DEFAULTS["benign_dir"],
                "content_dir": content_dir or _DEFAULTS["content_dir"],
                "clone_dir": _DEFAULTS["clone_dir"],
                "output_dir": _DEFAULTS["output_dir"],
                "ps_functions": ps_functions,
                "dotnet_zip": st.session_state.get("fileless_config", {}).get("dotnet_zip"),
                "nb_files": st.session_state.get("fileless_config", {}).get("nb_files", []),
            }

            if not fileless_config_ready:
                st.markdown(
                    '<div style="background:#FFF7ED;border:1px solid #FED7AA;border-radius:8px;'
                    'padding:0.6rem 0.9rem;font-size:0.82rem;color:#92400E;margin:0.75rem 0;">'
                    '<b>Required:</b> VT API key, GitHub token, repo URL, benign samples directory, and Cybereason content directory must all be filled in before continuing.'
                    '</div>',
                    unsafe_allow_html=True,
                )

            st.markdown('<div style="height:0.5rem"></div>', unsafe_allow_html=True)
            st.divider()

        # ── Rule file upload (optional for Fileless — notebook generates its own) ──
        upload_label = "Upload seed YARA rules (optional — notebook generates its own)" if is_fileless else "Upload detection rule files"
        uploaded_files = st.file_uploader(
            upload_label,
            type=["json", "yar", "yara", "yml", "yaml"],
            accept_multiple_files=True,
            help="Supported: JSON, YARA (.yar/.yara), Sigma (.yml/.yaml)",
        )

        # For Fileless: allow proceeding without rule files (notebook generates them)
        if not uploaded_files:
            if not is_fileless:
                st.markdown(
                    '<div class="empty-state">'
                    '<div class="empty-state-title">Upload rule files to begin</div>'
                    '<div class="empty-state-sub">Drag and drop or click Browse files above</div>'
                    '</div>', unsafe_allow_html=True,
                )
            if st.button("← Back to Engine Select", key="back_from_rules"):
                _back("pick_engine")

            # Fileless can continue without rule files
            if is_fileless:
                st.markdown('<div style="height:0.25rem"></div>', unsafe_allow_html=True)
                fl_cfg_now = st.session_state.get("fileless_config", {})
                nb_ready = bool(fl_cfg_now.get("nb_files"))
                cfg_ready = bool(fl_cfg_now.get("vt_api_key") and fl_cfg_now.get("gh_token")
                                 and fl_cfg_now.get("gh_repo") and fl_cfg_now.get("benign_dir")
                                 and fl_cfg_now.get("content_dir"))
                if st.button(
                    "Continue to Run Automation →",
                    type="primary",
                    use_container_width=True,
                    disabled=not (nb_ready and cfg_ready),
                    help="Fill in all required fields and upload at least one notebook to continue" if not (nb_ready and cfg_ready) else "",
                    key="fl_continue_no_rules",
                ):
                    st.session_state["release_rule_files"] = []
                    st.session_state["release_uploaded_files_ref"] = []
                    st.session_state.parse_result = {"files": [], "total_rules": 0}
                    # Copy notebook queue from fileless config
                    st.session_state["release_nb_queue"] = fl_cfg_now["nb_files"]
                    st.session_state["release_nb_index"] = 0
                    st.session_state["release_nb_all_outputs"] = []
                    st.session_state["release_step"] = "run_notebook"
                    st.rerun()
            return

        col_parse, col_back = st.columns([3, 1])
        with col_parse:
            parse_btn = st.button("Parse & Validate", type="primary", use_container_width=True)
        with col_back:
            if st.button("← Back", key="back_upload", use_container_width=True):
                _back("pick_engine")

        if parse_btn:
            with st.spinner("Parsing files..."):
                files = [("files", (f.name, f.getvalue(), "application/octet-stream")) for f in uploaded_files]
                resp = api_post("/api/upload/parse-multiple", files=files)
                if resp.ok:
                    st.session_state.parse_result = resp.json()
                    # Also store uploaded file bytes for later notebook execution
                    st.session_state["release_rule_files"] = [
                        (f.name, f.getvalue()) for f in uploaded_files
                    ]
                    st.session_state["release_uploaded_files_ref"] = [
                        (f.name, f.getvalue()) for f in uploaded_files
                    ]
                    # For Fileless: if notebooks were uploaded in config, copy them to queue
                    if is_fileless:
                        fl_cfg_now = st.session_state.get("fileless_config", {})
                        if fl_cfg_now.get("nb_files"):
                            st.session_state["release_nb_queue"] = fl_cfg_now["nb_files"]
                            st.session_state["release_nb_index"] = 0
                            st.session_state["release_nb_all_outputs"] = []
                    st.rerun()
                else:
                    st.error(f"Parse failed: {resp.text}")
                    return

        parse_result = st.session_state.get("parse_result")
        if not parse_result:
            return

        st.markdown(f'<div class="sec">Parsed Rules — {parse_result["total_rules"]} found</div>',
                    unsafe_allow_html=True)

        all_rules = []
        for fr in parse_result["files"]:
            fmt = fr.get("format", "?")
            st.markdown(f'**{fr["filename"]}** — {fr["rules_found"]} rules '
                        f'<span class="rule-fmt">{fmt}</span>', unsafe_allow_html=True)
            for e in fr.get("validation_errors", []):
                st.error(e)
            for w in fr.get("validation_warnings", []):
                st.warning(w)
            all_rules.extend(fr["rules"])

        if not all_rules:
            st.warning("No valid rules found in the uploaded files.")
            return

        st.markdown("")
        next_step = "bep_validation" if is_bep else "run_notebook"
        next_label = "Continue to BEP Validation →" if is_bep else "Continue to Run Automation →"
        if st.button(next_label, type="primary", use_container_width=True):
            st.session_state["release_step"] = next_step
            st.rerun()
        return

    # ── Step 3 (BEP): Sigma Validation & FP Testing ───────────────────────────
    if step == "bep_validation":
        st.markdown(build_stepper([
            ("Select Engine",       "done"),
            ("Upload Rules",        "done"),
            ("BEP Validation",      "active"),
            ("Run Automation",      "upcoming"),
            ("Configure & Prepare", "upcoming"),
        ]), unsafe_allow_html=True)

        # ── NecroOwl Guide Overlay ────────────────────────────────────────────
        if st.session_state.get("bep_show_guide", False):
            _render_necroowl_guide()
            return

        # Engine banner + guide button + top back button
        col_banner, col_guide_btn, col_back_top = st.columns([4, 2, 1])
        with col_banner:
            st.markdown(
                f'<div style="background:var(--purple-bg);border:1px solid var(--purple-border);border-radius:8px;'
                f'padding:0.6rem 1rem;display:flex;align-items:center;gap:8px;">'
                f'<span style="color:var(--purple-accent);width:18px;height:18px;display:inline-flex;">{ICON_CPU}</span>'
                f'<span style="color:var(--text-secondary);font-size:0.88rem;">Engine: '
                f'<b style="color:var(--purple-accent);">{sel_group["label"]}</b> — BEP rule validation pipeline</span>'
                f'</div>',
                unsafe_allow_html=True,
            )
        with col_guide_btn:
            st.markdown("""
            <style>
            button[kind="secondary"][data-testid="baseButton-secondary"]:has(+ *) { display:none; }
            div[data-testid="column"]:nth-child(2) > div > div > div > button {
                background: rgba(124,58,237,0.07) !important;
                border: 1.5px solid #7C3AED !important;
                color: #7C3AED !important;
                font-weight: 600 !important;
                font-size: 0.84rem !important;
                letter-spacing: 0.01em !important;
            }
            div[data-testid="column"]:nth-child(2) > div > div > div > button:hover {
                background: rgba(124,58,237,0.14) !important;
                border-color: #6D28D9 !important;
                color: #6D28D9 !important;
            }
            </style>
            """, unsafe_allow_html=True)
            if st.button("How to NecroOwl ↗", key="bep_guide_btn", use_container_width=True):
                st.session_state["bep_show_guide"] = not st.session_state.get("bep_show_guide", False)
                st.rerun()
        with col_back_top:
            if st.button("← Back", key="back_bep_top", use_container_width=True):
                _back("upload_rules")

        st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)

        # ── Section 1: Sigma Validation ──────────────────────────────────────
        st.markdown('<div class="sec">① Sigma Validation</div>', unsafe_allow_html=True)
        st.markdown(
            '<div style="font-size:0.84rem;color:var(--text-secondary);margin-bottom:0.8rem;line-height:1.6;">'
            'Before deploying, every Sigma rule must be converted with the Cybereason Sigma library to verify '
            'it is syntactically correct. Run each command below in your terminal and confirm the output is valid.'
            '<br><a href="https://cybereason.atlassian.net/wiki/spaces/SR/pages/30876467322/Sigma+to+RulesEngine+Conversion" '
            'target="_blank" rel="noopener noreferrer" '
            'style="color:var(--purple-accent);font-size:0.8rem;">Sigma Cybereason documentation ↗</a>'
            '</div>',
            unsafe_allow_html=True,
        )

        rule_files = st.session_state.get("release_rule_files", [])
        sigma_files = [fname for fname, _ in rule_files if fname.lower().endswith((".yml", ".yaml"))]

        if not sigma_files:
            st.markdown(
                '<div style="background:var(--amber-bg,#FFFBEB);border:1px solid var(--amber-border,#FCD34D);'
                'border-radius:8px;padding:0.75rem 1rem;font-size:0.84rem;color:var(--text-secondary);">'
                '⚠ No Sigma (.yml/.yaml) files found in this upload. '
                'BEP rules should be Sigma format. You can still proceed.</div>',
                unsafe_allow_html=True,
            )
        else:
            for fname in sigma_files:
                cmd = f"sigma convert -t cybereason -p cybereason -f rules_engine -o - '{fname}'"
                st.markdown(
                    f'<div style="background:#0F172A;border:1px solid #1E293B;border-radius:8px;'
                    f'padding:0.85rem 1.1rem;margin-bottom:0.5rem;font-family:JetBrains Mono,monospace;">'
                    f'<div style="font-size:0.65rem;color:#64748B;text-transform:uppercase;letter-spacing:0.08em;'
                    f'margin-bottom:0.4rem;">{fname}</div>'
                    f'<div style="font-size:0.8rem;color:#A5F3FC;white-space:pre-wrap;word-break:break-all;">{cmd}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

        st.markdown(
            '<div style="background:var(--purple-bg);border:1px solid var(--purple-border);'
            'border-radius:8px;padding:0.65rem 1rem;font-size:0.82rem;color:var(--text-dim);'
            'font-family:JetBrains Mono,monospace;margin-top:0.25rem;">'
            '// run the command above · if conversion succeeds the rule is syntactically valid<br>'
            '// errors will be printed to stderr · warnings are acceptable</div>',
            unsafe_allow_html=True,
        )

        # ── Section 2: FP Testing ─────────────────────────────────────────────
        st.markdown('<div class="sec" style="margin-top:1.5rem;">② False Positive Testing</div>', unsafe_allow_html=True)
        st.markdown(
            '<div style="font-size:0.84rem;color:var(--text-secondary);margin-bottom:0.9rem;line-height:1.6;">'
            'Create a NecroOwl query from your rule and run it against customer environments for the last two weeks. '
            'Review the results in Observe. If the rule generates excessive FPs, tune or do not deploy.'
            '</div>',
            unsafe_allow_html=True,
        )

        ICON_EXTERNAL_LINK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg>'

        lc, rc = st.columns(2)
        for col, tool_name, tool_url, tool_desc, tool_color in [
            (lc, "NecroOwl", "https://necro-owl.cybereason.luminatesec.com/#/dashboard",
             "GSOC threat hunting · run your rule as a query across customer environments",
             "var(--purple-accent)"),
            (rc, "Observe",
             "https://186687102227.observeinc.com/workspace/41049221/worksheet/Necro-Owl-Execution-Results-Worksheet-41876517",
             "Execution results · review FP hits from the last 24h / 2-week window",
             "var(--indigo-accent)"),
        ]:
            with col:
                st.markdown(
                    f'<a href="{tool_url}" target="_blank" rel="noopener noreferrer" style="text-decoration:none;">'
                    f'<div style="background:#FFFFFF;border:2px solid var(--border-default);border-radius:12px;'
                    f'padding:1.1rem 1.2rem;cursor:pointer;transition:border-color .15s,box-shadow .15s;'
                    f'box-shadow:0 1px 4px rgba(0,0,0,0.06);" '
                    f'onmouseover="this.style.borderColor=\'#7C3AED\';this.style.boxShadow=\'0 4px 16px rgba(124,58,237,0.15)\'" '
                    f'onmouseout="this.style.borderColor=\'var(--border-default)\';this.style.boxShadow=\'0 1px 4px rgba(0,0,0,0.06)\'">'
                    f'<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:0.4rem;">'
                    f'<span style="font-weight:700;font-size:1rem;color:{tool_color};">{tool_name}</span>'
                    f'<span style="width:16px;height:16px;color:var(--text-dim);display:inline-flex;">{ICON_EXTERNAL_LINK}</span>'
                    f'</div>'
                    f'<div style="font-size:0.77rem;color:var(--text-secondary);line-height:1.5;">{tool_desc}</div>'
                    f'</div></a>',
                    unsafe_allow_html=True,
                )

        st.markdown(
            '<div style="background:var(--purple-bg);border:1px solid var(--purple-border);'
            'border-radius:8px;padding:0.65rem 1rem;font-size:0.82rem;color:var(--text-dim);'
            'font-family:JetBrains Mono,monospace;margin-top:0.5rem;">'
            '// run query in NecroOwl · wait for results (runs once/day) · review in Observe<br>'
            '// if hits > acceptable threshold → tune rule and re-validate</div>',
            unsafe_allow_html=True,
        )

        # ── Section 3: Confirmation Gate ─────────────────────────────────────
        st.markdown('<div class="sec" style="margin-top:1.5rem;">③ Confirm &amp; Proceed</div>', unsafe_allow_html=True)

        st.markdown(
            '<div style="background:#FFFFFF;border:1px solid #E5E7EB;border-radius:10px;'
            'padding:1.1rem 1.3rem;margin-bottom:0.75rem;">'
            '<div style="font-size:0.82rem;font-weight:600;color:var(--text-primary);margin-bottom:0.6rem;">'
            'Sigma Validation</div>',
            unsafe_allow_html=True,
        )
        sigma_checked = st.checkbox(
            "I ran sigma convert and the rule passed validation without errors",
            key="bep_sigma_chk",
            value=st.session_state.get("release_bep_sigma_passed", False),
        )
        st.session_state["release_bep_sigma_passed"] = sigma_checked
        st.markdown('</div>', unsafe_allow_html=True)

        # SVG icons — purple outlined, knowledge-base style
        _ICON_FP_CLEAN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>'
        _ICON_FP_TUNED = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>'
        _ICON_FP_BLOCK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="4.93" y1="4.93" x2="19.07" y2="19.07"/></svg>'

        fp_opts = [
            ("no_fps",        "No false positives",    "Rule is clean and ready to proceed",         _ICON_FP_CLEAN),
            ("fps_tuned",     "False positives tuned", "FPs were found but the rule has been tuned", _ICON_FP_TUNED),
            ("cannot_deploy", "Excessive FPs",         "Rule cannot be deployed in this state",      _ICON_FP_BLOCK),
        ]

        current_fp = st.session_state.get("release_bep_fp_result", "no_fps")

        st.markdown(
            '<div style="font-size:0.82rem;font-weight:600;color:var(--text-primary);'
            'margin-bottom:0.6rem;">FP Test Result</div>',
            unsafe_allow_html=True,
        )

        # Inject CSS to style the radio widget with purple accent
        st.markdown("""
        <style>
        div[data-testid="stRadio"] label {
            background: #FFFFFF;
            border: 1px solid #E5E7EB;
            border-radius: 10px;
            padding: 0.65rem 1rem;
            margin-bottom: 0.35rem;
            display: flex;
            align-items: center;
            cursor: pointer;
            transition: border-color .15s;
        }
        div[data-testid="stRadio"] label:hover {
            border-color: #7C3AED;
        }
        div[data-testid="stRadio"] label[data-checked="true"],
        div[data-testid="stRadio"] label[aria-checked="true"] {
            border: 2px solid #7C3AED;
            background: rgba(124,58,237,0.04);
        }
        div[data-testid="stRadio"] [data-testid="stMarkdownContainer"] p {
            font-size: 0.84rem;
            font-weight: 600;
            color: var(--text-primary);
            margin: 0;
        }
        div[data-testid="stRadio"] input[type="radio"] {
            accent-color: #7C3AED;
            width: 16px;
            height: 16px;
        }
        </style>
        """, unsafe_allow_html=True)

        fp_keys   = [o[0] for o in fp_opts]
        fp_labels = []
        for fp_key, fp_title, fp_desc, fp_icon in fp_opts:
            fp_labels.append(f"**{fp_title}** — {fp_desc}")

        fp_radio_val = st.radio(
            "FP Test Result",
            options=fp_keys,
            format_func=lambda k: dict(zip(fp_keys, fp_labels))[k],
            index=fp_keys.index(current_fp),
            key="bep_fp_radio_v2",
            label_visibility="collapsed",
        )
        st.session_state["release_bep_fp_result"] = fp_radio_val

        fp_result = st.session_state.get("release_bep_fp_result", "no_fps")

        # ── Section 4: Upload to Git ──────────────────────────────────────────
        _ICON_GIT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="18" r="3"/><circle cx="6" cy="6" r="3"/><circle cx="18" cy="6" r="3"/><path d="M18 9v1a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V9"/><line x1="12" y1="12" x2="12" y2="15"/></svg>'
        _ICON_TAG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M20.59 13.41l-7.17 7.17a2 2 0 0 1-2.83 0L2 12V2h10l8.59 8.59a2 2 0 0 1 0 2.82z"/><line x1="7" y1="7" x2="7.01" y2="7"/></svg>'
        _ICON_EXT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/><polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/></svg>'
        _GIT_REPO_URL     = "https://github.com/cybereason-labs/Security-Content-PCP/tree/Core/Windows/Expert/Rules"
        _GIT_RELEASES_URL = "https://github.com/cybereason-labs/Security-Content-PCP/releases/new"

        st.markdown('<div class="sec" style="margin-top:1.5rem;">④ Upload to Git</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div style="background:#FFFFFF;border:1px solid #E5E7EB;border-radius:10px;padding:1.1rem 1.3rem;margin-bottom:0.5rem;">'
            f'<div style="font-size:0.82rem;color:var(--text-secondary);margin-bottom:0.9rem;line-height:1.55;">'
            f'After testing, upload the rule to the BEP Git repository. All work must be performed on the <b>Core</b> branch. '
            f'A PR validation process runs automatically — if it fails you will receive an email. '
            f'Once checks pass, the PR must be reviewed and approved by the <b>Security Research Manager</b> before merging.'
            f'</div>'
            f'<a href="{_GIT_REPO_URL}" target="_blank" rel="noopener noreferrer" style="text-decoration:none;">'
            f'<div style="background:#FFFFFF;border:2px solid #E5E7EB;border-radius:10px;'
            f'padding:0.9rem 1.1rem;cursor:pointer;transition:border-color .15s,box-shadow .15s;" '
            f'onmouseover="this.style.borderColor=\'#7C3AED\';this.style.boxShadow=\'0 4px 16px rgba(124,58,237,0.12)\'" '
            f'onmouseout="this.style.borderColor=\'#E5E7EB\';this.style.boxShadow=\'none\'">'
            f'<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:0.35rem;">'
            f'<span style="font-weight:700;font-size:0.95rem;color:#7C3AED;">Security-Content-PCP — Core Branch</span>'
            f'<span style="width:15px;height:15px;color:#9CA3AF;flex-shrink:0;display:inline-flex;">{_ICON_EXT}</span>'
            f'</div>'
            f'<div style="font-size:0.77rem;color:#6B7280;line-height:1.4;">'
            f'<span style="display:inline-flex;align-items:center;gap:5px;vertical-align:middle;">'
            f'<span style="width:13px;height:13px;color:#7C3AED;display:inline-flex;">{_ICON_GIT}</span>'
            f'Core / Windows / Expert / Rules'
            f'</span>'
            f'</div>'
            f'</div></a>'
            f'</div>',
            unsafe_allow_html=True,
        )

        git_checked = st.checkbox(
            "I have opened a PR on the Core branch and it passed all validation checks",
            key="bep_git_chk",
            value=st.session_state.get("release_bep_git_done", False),
        )
        st.session_state["release_bep_git_done"] = git_checked

        # ── Section 5: Create a Release ───────────────────────────────────────
        st.markdown('<div class="sec" style="margin-top:1.5rem;">⑤ Create a Release</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div style="background:#FFFFFF;border:1px solid #E5E7EB;border-radius:10px;padding:1.1rem 1.3rem;margin-bottom:0.5rem;">'
            f'<div style="font-size:0.82rem;color:var(--text-secondary);margin-bottom:0.9rem;line-height:1.55;">'
            f'After the PR has been merged, create a new GitHub Release. '
            f'Follow the naming convention: <b>Core_&lt;major&gt;.&lt;minor&gt;</b> '
            f'(e.g. <code style="background:#F3F4F6;padding:1px 6px;border-radius:4px;font-size:0.8rem;">Core_1.3</code>, '
            f'<code style="background:#F3F4F6;padding:1px 6px;border-radius:4px;font-size:0.8rem;">Core_3.2</code>). '
            f'All releases must be created from the <b>Core</b> branch.'
            f'</div>'
            f'<a href="{_GIT_RELEASES_URL}" target="_blank" rel="noopener noreferrer" style="text-decoration:none;">'
            f'<div style="background:#FFFFFF;border:2px solid #E5E7EB;border-radius:10px;'
            f'padding:0.9rem 1.1rem;cursor:pointer;transition:border-color .15s,box-shadow .15s;" '
            f'onmouseover="this.style.borderColor=\'#7C3AED\';this.style.boxShadow=\'0 4px 16px rgba(124,58,237,0.12)\'" '
            f'onmouseout="this.style.borderColor=\'#E5E7EB\';this.style.boxShadow=\'none\'">'
            f'<div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:0.35rem;">'
            f'<span style="font-weight:700;font-size:0.95rem;color:#7C3AED;">Create GitHub Release</span>'
            f'<span style="width:15px;height:15px;color:#9CA3AF;flex-shrink:0;display:inline-flex;">{_ICON_EXT}</span>'
            f'</div>'
            f'<div style="font-size:0.77rem;color:#6B7280;line-height:1.4;">'
            f'<span style="display:inline-flex;align-items:center;gap:5px;vertical-align:middle;">'
            f'<span style="width:13px;height:13px;color:#7C3AED;display:inline-flex;">{_ICON_TAG}</span>'
            f'Security-Content-PCP &nbsp;·&nbsp; Core branch &nbsp;·&nbsp; Format: Core_&lt;major&gt;.&lt;minor&gt;'
            f'</span>'
            f'</div>'
            f'</div></a>'
            f'</div>',
            unsafe_allow_html=True,
        )

        release_checked = st.checkbox(
            "I have created the GitHub Release following the Core_<major>.<minor> naming convention",
            key="bep_release_chk",
            value=st.session_state.get("release_bep_release_done", False),
        )
        st.session_state["release_bep_release_done"] = release_checked

        if fp_result == "cannot_deploy":
            st.markdown(
                f'<div style="background:#FEF2F2;border:1px solid #FECACA;border-radius:8px;'
                f'padding:0.75rem 1rem;font-size:0.84rem;color:#991B1B;margin-bottom:0.75rem;margin-top:0.25rem;">'
                f'<b>Cannot deploy:</b> This rule has excessive false positives. '
                f'Tune the rule before proceeding to release preparation.</div>',
                unsafe_allow_html=True,
            )

        git_done     = st.session_state.get("release_bep_git_done", False)
        release_done = st.session_state.get("release_bep_release_done", False)
        can_continue = sigma_checked and fp_result in ("no_fps", "fps_tuned") and git_done and release_done

        col_cont, col_back_bep = st.columns([3, 1])
        with col_cont:
            if st.button(
                "Continue to Run Automation →",
                type="primary",
                disabled=not can_continue,
                use_container_width=True,
                key="bep_continue",
                help="" if can_continue else "Complete both confirmations above to proceed",
            ):
                st.session_state["release_step"] = "run_notebook"
                st.rerun()
        with col_back_bep:
            if st.button("← Back", key="back_bep", use_container_width=True):
                _back("upload_rules")
        return

    # ── Step 3: Run Notebook ──────────────────────────────────────────────────
    if step == "run_notebook":
        st.markdown(build_stepper([
            ("Select Engine", "done"),
            ("Upload Rules", "done"),
            ("Run Automation", "active"),
            ("Configure & Prepare", "upcoming"),
        ]), unsafe_allow_html=True)

        st.markdown(
            f'<div style="background:var(--purple-bg);border:1px solid var(--purple-border);border-radius:8px;'
            f'padding:0.6rem 1rem;margin-bottom:1rem;display:flex;align-items:center;gap:8px;">'
            f'<span style="color:var(--purple-accent);width:18px;height:18px;display:inline-flex;">{ICON_CPU}</span>'
            f'<span style="color:var(--text-secondary);font-size:0.88rem;">Engine: '
            f'<b style="color:var(--purple-accent);">{sel_group["label"]}</b></span>'
            f'</div>',
            unsafe_allow_html=True,
        )

        run_id = st.session_state.get("release_run_id")
        run_done = st.session_state.get("release_run_done", False)

        if not run_id:
            import os as _os

            # ── Bundled notebook path (shipped with repo) ─────────────────────
            _BUNDLED_NB_PATH = _os.path.join(
                _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))),
                "adv_fileless_automation.ipynb",
            )
            _bundled_nb_exists = _os.path.isfile(_BUNDLED_NB_PATH)

            # ── Determine notebook source (priority: pre-flight > bundled > upload) ──
            # Pre-flight notebooks uploaded in Step 2 (highest priority)
            _preflight_nbs = st.session_state.get("fileless_config", {}).get("nb_files", []) if is_fileless else []

            # Toggle to switch away from auto-selected source
            _use_custom = st.session_state.get("fl_nb_use_custom", False)

            # ── Source banner + switch toggle ─────────────────────────────────
            if is_fileless:
                if _preflight_nbs and not _use_custom:
                    # Notebooks from pre-flight config
                    _nb_names = ", ".join(n for n, _ in _preflight_nbs)
                    st.markdown(
                        f'<div style="background:#F0FDF4;border:1px solid #BBF7D0;border-radius:8px;'
                        f'padding:0.75rem 1rem;margin-bottom:0.5rem;display:flex;align-items:flex-start;gap:10px;">'
                        f'<span style="color:#16A34A;font-size:1rem;">✓</span>'
                        f'<div style="font-size:0.88rem;color:var(--text-secondary);flex:1;">'
                        f'<b style="color:#15803D;">Notebooks loaded from pre-flight config</b><br>'
                        f'<span style="font-family:JetBrains Mono,monospace;font-size:0.82rem;color:var(--text-primary);">{_nb_names}</span><br>'
                        f'<span style="font-size:0.79rem;color:var(--text-muted);">{len(_preflight_nbs)} notebook{"s" if len(_preflight_nbs)>1 else ""} · all Fileless env vars injected</span>'
                        f'</div></div>',
                        unsafe_allow_html=True,
                    )
                    if st.checkbox("Use a different notebook instead", key="fl_nb_use_custom",
                                   help="Override with a custom upload or the bundled automation"):
                        st.rerun()
                    _active_nbs = _preflight_nbs
                    nb_files = None

                elif _bundled_nb_exists and not _use_custom:
                    # Auto-load the bundled adv_fileless_automation.ipynb
                    _bundled_bytes = open(_BUNDLED_NB_PATH, "rb").read()
                    _bundled_size_kb = len(_bundled_bytes) / 1024
                    _active_nbs = [("adv_fileless_automation.ipynb", _bundled_bytes)]
                    nb_files = None
                    st.markdown(
                        f'<div style="background:#F0FDF4;border:1px solid #BBF7D0;border-radius:8px;'
                        f'padding:0.75rem 1rem;margin-bottom:0.5rem;display:flex;align-items:flex-start;gap:10px;">'
                        f'<span style="color:#16A34A;font-size:1rem;">✓</span>'
                        f'<div style="font-size:0.88rem;color:var(--text-secondary);flex:1;">'
                        f'<b style="color:#15803D;">Bundled Fileless automation loaded automatically</b><br>'
                        f'<span style="font-family:JetBrains Mono,monospace;font-size:0.82rem;color:var(--text-primary);">adv_fileless_automation.ipynb</span>'
                        f'<span style="background:var(--sprint-bg);color:var(--sprint-accent);border:1px solid var(--sprint-border);'
                        f'border-radius:4px;padding:1px 7px;font-size:0.72rem;font-weight:600;margin-left:8px;">'
                        f'{_bundled_size_kb:.0f} KB</span><br>'
                        f'<span style="font-size:0.79rem;color:var(--text-muted);">All Fileless env vars from the pre-flight form will be injected</span>'
                        f'</div></div>',
                        unsafe_allow_html=True,
                    )
                    if st.checkbox("Use a different notebook instead", key="fl_nb_use_custom",
                                   help="Upload a custom notebook to run instead of the bundled one"):
                        st.rerun()

                else:
                    # Custom upload mode (user opted out of auto-select, or no bundled file)
                    _active_nbs = []
                    if _use_custom:
                        st.markdown(
                            f'<div style="background:var(--purple-bg);border:1px solid var(--purple-border);border-radius:8px;'
                            f'padding:0.6rem 1rem;margin-bottom:0.5rem;font-size:0.85rem;color:var(--text-secondary);">'
                            f'<b style="color:var(--purple-accent);">Custom notebook mode</b> — '
                            f'upload your own <code>.ipynb</code> file(s). All Fileless env vars will still be injected.'
                            f'<span style="margin-left:8px;font-size:0.78rem;color:var(--text-muted);">'
                            f'(uncheck "Use a different notebook" above to go back to the bundled automation)</span>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )
                        # Show the checkbox again so user can uncheck it
                        if not st.checkbox("Use a different notebook instead", value=True, key="fl_nb_use_custom"):
                            st.rerun()
                    else:
                        st.info("No bundled Fileless notebook found on this server. Upload one below.")

                    nb_files = st.file_uploader(
                        "Automation notebooks (.ipynb)",
                        type=["ipynb"],
                        accept_multiple_files=True,
                        key="nb_upload",
                        help="Upload one or more Jupyter notebooks to run sequentially",
                    )
            else:
                # Non-Fileless engines: standard upload UI
                _active_nbs = []
                st.markdown(
                    f'<div style="background:var(--purple-bg);border:1px solid var(--purple-border);border-radius:8px;'
                    f'padding:0.75rem 1rem;margin-bottom:1rem;display:flex;align-items:flex-start;gap:10px;">'
                    f'<span style="color:var(--purple-accent);width:18px;height:18px;flex-shrink:0;margin-top:1px;display:inline-flex;">{ICON_NOTEBOOK}</span>'
                    f'<div style="font-size:0.88rem;color:var(--text-secondary);">'
                    f'<b style="color:var(--purple-accent);">Upload automation notebooks (.ipynb)</b><br>'
                    f'You can upload <b>multiple notebooks</b> — they will run in order. '
                    f'Rule files will be available as relative paths inside <code>rules/</code> (e.g. <code>rules/my_rule.yar</code>).'
                    f'</div></div>',
                    unsafe_allow_html=True,
                )
                nb_files = st.file_uploader(
                    "Automation notebooks (.ipynb)",
                    type=["ipynb"],
                    accept_multiple_files=True,
                    key="nb_upload",
                    help="Upload one or more Jupyter notebooks to run sequentially",
                )

            _has_nbs = bool(_active_nbs or nb_files)
            col_run, col_back, col_skip = st.columns([3, 1, 2])
            with col_back:
                if st.button("← Back", key="back_nb", use_container_width=True):
                    _back("bep_validation" if is_bep else "upload_rules")
            with col_skip:
                if st.button("Skip automation →", key="skip_nb", use_container_width=True,
                             help="Go straight to release configuration without running a notebook"):
                    st.session_state["release_step"] = "configure"
                    st.rerun()
            with col_run:
                _nb_label_count = len(_active_nbs) if _active_nbs else (len(nb_files) if nb_files else 0)
                run_btn = st.button(
                    f"Run {'Notebooks' if _nb_label_count > 1 else 'Notebook'}",
                    type="primary",
                    use_container_width=True,
                    disabled=not _has_nbs,
                    key="run_nb_btn",
                )

            if run_btn and _has_nbs:
                # Priority: active (bundled/pre-flight) → freshly uploaded
                if _active_nbs:
                    _nb_tuples = _active_nbs
                else:
                    _nb_tuples = [(f.name, f.getvalue()) for f in nb_files]

                rule_files = st.session_state.get("release_rule_files", [])
                with st.spinner("Submitting notebook execution…"):
                    st.session_state["release_nb_queue"] = _nb_tuples
                    st.session_state["release_nb_index"] = 0
                    st.session_state["release_nb_all_outputs"] = []

                    first_nb_name, first_nb_bytes = _nb_tuples[0]
                    files_payload = [
                        ("notebook", (first_nb_name, first_nb_bytes, "application/octet-stream")),
                    ]
                    for fname, fbytes in rule_files:
                        files_payload.append(("rules", (fname, fbytes, "application/octet-stream")))

                    # Inject Fileless config as env vars + supplemental zips
                    import json as _json
                    fl_cfg_run = st.session_state.get("fileless_config", {})
                    if fl_cfg_run:
                        env_vars = {}
                        if fl_cfg_run.get("vt_api_key"):   env_vars["VT_API_KEY"] = fl_cfg_run["vt_api_key"]
                        if fl_cfg_run.get("gh_token"):     env_vars["GITHUB_TOKEN"] = fl_cfg_run["gh_token"]
                        if fl_cfg_run.get("gh_repo"):      env_vars["GITHUB_REPO"] = fl_cfg_run["gh_repo"]
                        if fl_cfg_run.get("gh_branch"):    env_vars["GITHUB_BRANCH"] = fl_cfg_run["gh_branch"]
                        if fl_cfg_run.get("benign_dir"):   env_vars["BENIGN_SAMPLES_DIR"] = fl_cfg_run["benign_dir"]
                        if fl_cfg_run.get("content_dir"):   env_vars["CYBEREASON_CONTENT_DIR"] = fl_cfg_run["content_dir"]
                        if fl_cfg_run.get("clone_dir"):     env_vars["CLONE_DIR"] = fl_cfg_run["clone_dir"]
                        if fl_cfg_run.get("output_dir"):    env_vars["OUTPUT_DIR"] = fl_cfg_run["output_dir"]
                        if fl_cfg_run.get("ps_functions"):  env_vars["PS_FUNCTIONS_LIST"] = fl_cfg_run["ps_functions"]
                        if fl_cfg_run.get("vt_final_query"): env_vars["VT_QUERY"] = fl_cfg_run["vt_final_query"]
                        env_vars["GIT_PUSH_DISABLED"] = "true"
                        if env_vars:
                            files_payload.append(("env_vars", (None, _json.dumps(env_vars), "application/json")))
                        # Attach .NET Namespaces zip if provided
                        dotnet_zip = fl_cfg_run.get("dotnet_zip")
                        if dotnet_zip:
                            zname, zbytes = dotnet_zip
                            files_payload.append(("supplemental_zips", (zname, zbytes, "application/zip")))

                    resp = api_post("/api/notebook/run", files=files_payload)
                    if resp.ok:
                        data = resp.json()
                        st.session_state["release_run_id"] = data["run_id"]
                        st.session_state["release_run_done"] = False
                        st.session_state["release_run_output"] = []
                        st.session_state["release_run_poll_after"] = 0
                        st.rerun()
                    else:
                        st.error(f"Failed to start notebook: {resp.text}")
            return

        # ── Live terminal output ───────────────────────────────────────────────
        import time as _time

        nb_queue = st.session_state.get("release_nb_queue", [])
        nb_index = st.session_state.get("release_nb_index", 0)
        nb_total = len(nb_queue)
        nb_name = nb_queue[nb_index][0] if nb_index < nb_total else "notebook"

        nb_counter = "" if nb_total <= 1 else f'<span style="margin-left:4px;font-size:0.75rem;color:var(--text-muted);">{nb_index+1} / {nb_total}</span>'
        # ── Terminal header — site palette ────────────────────────────────────
        st.markdown(
            f'<div style="background:#FFFFFF;border:1px solid var(--border-default);'
            f'border-radius:10px 10px 0 0;padding:0.65rem 1rem;'
            f'display:flex;align-items:center;gap:8px;'
            f'border-bottom:2px solid var(--purple-border);">'
            f'<span style="color:var(--purple-accent);width:18px;height:18px;display:inline-flex;">{ICON_TERMINAL}</span>'
            f'<span style="font-family:JetBrains Mono,monospace;font-size:0.88rem;font-weight:700;color:var(--text-primary);">Terminal Output</span>'
            f'<span style="background:var(--sprint-bg);color:var(--sprint-accent);border:1px solid var(--sprint-border);'
            f'border-radius:4px;padding:1px 8px;font-size:0.72rem;font-weight:600;font-family:JetBrains Mono,monospace;margin-left:6px;">'
            f'{nb_name}</span>'
            f'{nb_counter}'
            f'<span style="margin-left:auto;font-size:0.72rem;color:var(--text-dim);font-family:JetBrains Mono,monospace;">run: {run_id[:8]}…</span>'
            f'</div>',
            unsafe_allow_html=True,
        )

        # Poll for new output
        if not run_done:
            poll_after = st.session_state.get("release_run_poll_after", 0)
            try:
                poll_resp = requests.get(
                    f"{API}/api/notebook/run/{run_id}/poll",
                    params={"after": poll_after},
                    headers={"Authorization": f"Bearer {st.session_state.get('token', '')}"},
                    timeout=10,
                )
                if poll_resp.ok:
                    pd_data = poll_resp.json()
                    existing = st.session_state.get("release_run_output", [])
                    existing.extend(pd_data.get("lines", []))
                    st.session_state["release_run_output"] = existing
                    st.session_state["release_run_poll_after"] = pd_data.get("next_after", poll_after)
                    if pd_data.get("done"):
                        st.session_state["release_run_done"] = True
                        run_done = True
                        st.session_state["release_run_exit_code"] = pd_data.get("exit_code")
            except Exception as _poll_err:
                st.warning(f"Polling error: {_poll_err}")

        # ── Render terminal — light theme with colored line prefixes ──────────
        output_lines = st.session_state.get("release_run_output", [])

        def _colorize_line(raw: str) -> str:
            """Wrap special prefixes in colored spans."""
            import html as _html
            escaped = _html.escape(raw)
            if escaped.startswith("[HUB]"):
                return (f'<span style="color:var(--purple-accent);font-weight:600;">[HUB]</span>'
                        + f'<span style="color:var(--text-secondary);">{escaped[5:]}</span>')
            if escaped.startswith("[CELL"):
                return f'<span style="color:var(--sprint-accent);font-weight:700;">{escaped}</span>'
            if "[ERROR]" in escaped or "Error" in escaped or "Traceback" in escaped:
                return f'<span style="color:var(--red-accent);">{escaped}</span>'
            if escaped.startswith("[HUB] ERROR"):
                return f'<span style="color:var(--red-accent);font-weight:700;">{escaped}</span>'
            return f'<span style="color:var(--text-primary);">{escaped}</span>'

        if output_lines:
            colored_html = "".join(_colorize_line(ln) for ln in output_lines)
        else:
            colored_html = '<span style="color:var(--text-dim);">Waiting for output…</span>'

        st.markdown(
            f'<div style="background:#FAFAFA;border:1px solid var(--border-default);'
            f'border-top:none;border-radius:0 0 10px 10px;padding:1rem 1.25rem;'
            f'font-family:JetBrains Mono,monospace;font-size:0.80rem;'
            f'white-space:pre-wrap;word-break:break-all;'
            f'max-height:520px;overflow-y:auto;line-height:1.6;">'
            f'{colored_html}'
            f'</div>',
            unsafe_allow_html=True,
        )

        if run_done:
            exit_code = st.session_state.get("release_run_exit_code", 0)

            # ── Sequential notebook chaining ──────────────────────────────────
            next_index = nb_index + 1
            if exit_code == 0 and next_index < nb_total:
                # Auto-launch the next notebook in the queue
                rule_files = st.session_state.get("release_rule_files", [])
                next_name, next_bytes = nb_queue[next_index]
                files_payload = [
                    ("notebook", (next_name, next_bytes, "application/octet-stream")),
                ]
                for fname, fbytes in rule_files:
                    files_payload.append(("rules", (fname, fbytes, "application/octet-stream")))
                with st.spinner(f"Starting notebook {next_index + 1}/{nb_total}: {next_name}…"):
                    resp2 = api_post("/api/notebook/run", files=files_payload)
                    if resp2.ok:
                        # Save current run output into all_outputs list
                        all_out = st.session_state.get("release_nb_all_outputs", [])
                        all_out.append({
                            "name": nb_name,
                            "output": list(output_lines),
                            "exit_code": exit_code,
                        })
                        st.session_state["release_nb_all_outputs"] = all_out
                        st.session_state["release_nb_index"] = next_index
                        st.session_state["release_run_id"] = resp2.json()["run_id"]
                        st.session_state["release_run_done"] = False
                        st.session_state["release_run_output"] = []
                        st.session_state["release_run_poll_after"] = 0
                        st.rerun()
                    else:
                        st.error(f"Failed to start notebook {next_name}: {resp2.text}")
            else:
                # All notebooks done (or failed)
                all_out = st.session_state.get("release_nb_all_outputs", [])
                if all_out:
                    # Show summary of all runs
                    st.markdown(
                        f'<div style="background:#FFFFFF;border:1px solid var(--border-default);'
                        f'border-radius:8px;padding:0.75rem 1rem;margin-top:0.75rem;">'
                        f'<div style="font-weight:600;color:var(--text-primary);margin-bottom:0.5rem;">All notebooks completed</div>'
                        + "".join(
                            f'<div style="display:flex;align-items:center;gap:8px;padding:4px 0;border-top:1px solid var(--border-subtle);">'
                            f'<span style="color:{"var(--green-accent)" if r["exit_code"]==0 else "var(--red-accent)"};width:14px;height:14px;display:inline-flex;">{ICON_CHECK if r["exit_code"]==0 else ICON_ALERT}</span>'
                            f'<span style="font-family:JetBrains Mono,monospace;font-size:0.82rem;color:var(--text-secondary);">{r["name"]}</span>'
                            f'<span style="margin-left:auto;font-size:0.75rem;color:{"var(--green-accent)" if r["exit_code"]==0 else "var(--red-accent)"};">exit {r["exit_code"]}</span>'
                            f'</div>'
                            for r in all_out
                        )
                        + f'</div>',
                        unsafe_allow_html=True,
                    )

                if exit_code == 0:
                    st.success(f"{'All notebooks' if nb_total > 1 else 'Notebook'} finished successfully.")
                else:
                    st.warning(f"Notebook '{nb_name}' finished with exit code {exit_code}.")

                col_next, col_retry = st.columns([3, 1])
                with col_next:
                    if st.button("Continue to Configure & Prepare →", type="primary", use_container_width=True):
                        st.session_state["release_step"] = "configure"
                        st.rerun()
                with col_retry:
                    if st.button("Re-run notebooks", use_container_width=True):
                        st.session_state.pop("release_run_id", None)
                        st.session_state["release_run_done"] = False
                        st.session_state["release_run_output"] = []
                        st.session_state["release_run_poll_after"] = 0
                        st.session_state["release_nb_index"] = 0
                        st.session_state["release_nb_all_outputs"] = []
                        st.rerun()
        else:
            col_stop, col_refresh = st.columns([1, 1])
            with col_refresh:
                if st.button("Refresh output", key="nb_refresh", use_container_width=True):
                    st.rerun()
            # Auto-poll every 2 seconds while running
            _time.sleep(2)
            st.rerun()
        return

    # ── Step 4: Configure & Prepare ──────────────────────────────────────────
    if step == "configure":
        parse_result = st.session_state.get("parse_result")
        if not parse_result:
            st.warning("No parsed rules found. Please go back and upload rules.")
            if st.button("← Back to Upload Rules"):
                _back("upload_rules")
            return

        st.markdown(build_stepper([
            ("Select Engine", "done"),
            ("Upload Rules", "done"),
            ("Run Automation", "done"),
            ("Configure & Prepare", "active"),
        ]), unsafe_allow_html=True)

        all_rules = []
        for fr in parse_result["files"]:
            all_rules.extend(fr["rules"])

        rule_names = [r["rule_name"] for r in all_rules]
        selected = st.multiselect("Select rules to include", rule_names, default=rule_names)
        if not selected:
            st.warning("Select at least one rule.")
            return

        st.markdown('<div class="sec">Configure Release</div>', unsafe_allow_html=True)
        release_type = st.radio("Release Type", ["sprint", "hot_fix"],
                                format_func=lambda x: "Sprint Release" if x == "sprint" else "Hot Fix",
                                horizontal=True)
        description = st.text_area("Description (optional)", placeholder="Brief summary of what changed...")

        col_prep, col_back = st.columns([3, 1])
        with col_back:
            if st.button("← Back", key="back_configure", use_container_width=True):
                st.session_state["release_step"] = "run_notebook"
                st.rerun()
        with col_prep:
            prep_btn = st.button("Prepare Release", type="primary", use_container_width=True)

        if prep_btn:
            with st.spinner("Preparing release..."):
                rule_files_ref = st.session_state.get("release_uploaded_files_ref", [])
                if not rule_files_ref:
                    st.error("Rule files not found in session. Please go back and re-upload.")
                    return
                files_to_send = [
                    ("files", (fname, fbytes, "application/octet-stream"))
                    for fname, fbytes in rule_files_ref
                ]
                resp = api_post(
                    "/api/releases/prepare",
                    files=files_to_send,
                    data={
                        "release_type": release_type,
                        "description": description,
                        "selected_rules": ",".join(selected),
                    },
                )
                if resp.ok:
                    rel = resp.json()
                    # Clean up release wizard state
                    for k in ["release_step", "release_engine_group", "parse_result",
                              "release_rule_files", "release_uploaded_files_ref",
                              "release_run_id", "release_run_done", "release_run_output",
                              "release_run_poll_after", "release_run_exit_code"]:
                        st.session_state.pop(k, None)
                    st.session_state._just_prepared = True
                    st.session_state._prepared_version = rel["version"]
                    nav_to("release_detail", release_id=rel["id"])
                else:
                    body = resp.json() if resp.headers.get("content-type", "").startswith("application/json") else {}
                    st.error(f"Prepare failed: {body.get('detail', resp.text)}")
        return


# ---------------------------------------------------------------------------
# Release Detail — "Control Center" layout from Stitch
# ---------------------------------------------------------------------------

def release_detail_page():
    release_id = st.session_state.get("release_id")
    if not release_id:
        st.warning("No release selected.")
        if st.button("Go to Dashboard"):
            nav_to("dashboard")
        return

    resp = api_get(f"/api/releases/{release_id}")
    if not resp.ok:
        st.error("Failed to load release")
        return
    rel = resp.json()
    import html as html_mod

    is_pending = rel["status"] == "pending_publish"
    is_published = rel["status"] == "published"
    conf = rel.get("publish_confirmation")
    just_confirmed = st.session_state.pop("_just_confirmed", False)

    if st.button("\u2190 Back to Dashboard"):
        nav_to("dashboard")

    # -- Header: version + badges --
    st.markdown(
        f'<div class="detail-header">'
        f'<span class="detail-version">v{rel["version"]}</span>'
        f'{status_badge(rel["status"], rel)}'
        f'{type_badge(rel["release_type"])}'
        f'</div>',
        unsafe_allow_html=True)

    if rel.get("description"):
        st.caption(rel["description"])

    # -- Workflow stepper --
    st.markdown(workflow_stepper(rel["status"], rel), unsafe_allow_html=True)

    # -- Just-confirmed success --
    if just_confirmed and is_published:
        st.markdown(
            f'<div class="success-banner">'
            f'<span style="color:var(--green-accent);width:18px;height:18px;flex-shrink:0;display:inline-flex;margin-top:1px;">{ICON_CHECK}</span>'
            f'<div><b>Release v{rel["version"]} confirmed and published.</b> '
            f'Commit hash recorded. Jira epic created.</div>'
            f'</div>', unsafe_allow_html=True)

    # -- Release summary grid (Nano Banana metadata panel style) --
    items = rel["items"]
    meta = rel.get("package_metadata") or {}
    diff = meta.get("diff")
    fmts = meta.get("formats") or []

    n_rules = len(items)
    n_changed = sum(1 for i in items if i.get("change_type") in ("added", "modified", "removed"))

    # Derive counts by change type
    n_added = sum(1 for i in items if i.get("change_type") == "added")
    n_modified = sum(1 for i in items if i.get("change_type") == "modified")
    n_removed = sum(1 for i in items if i.get("change_type") == "removed")
    changes_str = f"+{n_added} added, ~{n_modified} modified, -{n_removed} removed" if n_changed else "no changes"

    # Jira status
    jira_status_key, jira_label, jira_cls = derive_jira_status(rel)
    jira_badge = f'<span class="badge badge-{jira_cls}" style="font-size:0.6rem;">{jira_label}</span>'

    # Verification status
    v_status_key, v_label, v_cls, v_desc = derive_verification_status(rel)
    v_badge = f'<span class="badge badge-{v_cls}" style="font-size:0.6rem;">{v_label}</span>'

    summary_rows = (
        f'<div class="release-summary-row"><span class="release-summary-key">Version</span>'
        f'<span class="release-summary-val">v{rel["version"]}</span></div>'
        f'<div class="release-summary-row"><span class="release-summary-key">Type</span>'
        f'<span class="release-summary-val">{type_badge(rel["release_type"])}</span></div>'
        f'<div class="release-summary-row"><span class="release-summary-key">Rules</span>'
        f'<span class="release-summary-val">{n_rules} total ({changes_str})</span></div>'
        f'<div class="release-summary-row"><span class="release-summary-key">Formats</span>'
        f'<span class="release-summary-val">{", ".join(fmts) if fmts else "\u2014"}</span></div>'
        f'<div class="release-summary-row"><span class="release-summary-key">Created by</span>'
        f'<span class="release-summary-val">{rel.get("created_by", "\u2014")}</span></div>'
        f'<div class="release-summary-row"><span class="release-summary-key">Created</span>'
        f'<span class="release-summary-val">{fmt_date(rel["created_at"])}</span></div>'
    )
    if conf:
        summary_rows += (
            f'<div class="release-summary-row"><span class="release-summary-key">Commit Hash</span>'
            f'<span class="release-summary-val">{conf["commit_hash"]}</span></div>'
            f'<div class="release-summary-row"><span class="release-summary-key">Confirmed by</span>'
            f'<span class="release-summary-val">{conf["confirmed_by"]} on {fmt_date(conf["confirmed_at"])}</span></div>'
        )
    summary_rows += (
        f'<div class="release-summary-row"><span class="release-summary-key">Verification</span>'
        f'<span class="release-summary-val">{v_badge}</span></div>'
        f'<div class="release-summary-row"><span class="release-summary-key">Jira</span>'
        f'<span class="release-summary-val">{jira_badge}</span></div>'
    )
    if rel.get("ai_summary"):
        summary_rows += (
            f'<div class="release-summary-row"><span class="release-summary-key">AI Summary</span>'
            f'<span class="release-summary-val"><span class="badge badge-sprint" style="font-size:0.58rem;">DETERMINISTIC</span></span></div>'
        )

    st.markdown(f'<div class="release-summary">{summary_rows}</div>', unsafe_allow_html=True)

    # -- Tabs --
    if is_pending:
        tab_commit, tab_changes, tab_meta = st.tabs(
            ["\u2003Commit & Publish", "\u2003Changes", "\u2003Details"])
    elif is_published:
        tab_record, tab_changes, tab_meta = st.tabs(
            ["\u2003Publish Record", "\u2003Changes", "\u2003Details"])
    else:
        tab_changes, tab_meta = st.tabs(["\u2003Changes", "\u2003Details"])

    # -- TAB: Commit & Publish (pending) — OPERATIONAL WORKFLOW --
    if is_pending:
        with tab_commit:
            st.markdown(
                f'<div class="trust-banner">'
                f'<span class="trust-icon" style="color:var(--amber-accent);display:inline-flex;">{ICON_LOCK}</span>'
                f'<div>The Detection Engineering Hub does <b>not</b> execute git commands. '
                f'You own the commit. Copy the instructions below, run them in your terminal, '
                f'then paste your commit hash to confirm.</div>'
                f'</div>', unsafe_allow_html=True)

            # -- Step 1: Prepared (done) --
            st.markdown(
                f'<div class="wf-step-v2 wf-step-v2-done">'
                f'<span class="wf-step-num wf-step-num-done">{ICON_CHECK}</span>'
                f'<div class="wf-step-body">'
                f'<div class="wf-step-title wf-step-title-done">Prepared</div>'
                f'<div class="wf-step-desc">Release v{rel["version"]} prepared with {n_rules} rules ({n_changed} changed)</div>'
                f'</div>'
                f'<span class="wf-connector wf-connector-done"></span>'
                f'</div>', unsafe_allow_html=True)

            # -- Step 2: Awaiting User Commit (active) --
            commit_msg = rel.get("suggested_commit_message", "")
            git_instr = rel.get("git_instructions", "")

            st.markdown(
                f'<div class="wf-step-v2 wf-step-v2-active">'
                f'<span class="wf-step-num wf-step-num-active">2</span>'
                f'<div class="wf-step-body">'
                f'<div class="wf-step-title wf-step-title-active">Awaiting User Commit</div>'
                f'<div class="wf-step-desc">Copy the commands below and run them in your terminal. You own this step.</div>'
                f'</div>'
                f'<span class="wf-connector wf-connector-active"></span>'
                f'</div>', unsafe_allow_html=True)

            # -- Commit message panel with copy (v2 terminal style) --
            escaped_msg = html_mod.escape(commit_msg)
            st.markdown(
                f'<div class="cmd-panel-v2">'
                f'<div class="cmd-panel-v2-header">'
                f'<div style="display:flex;align-items:center;gap:12px;">'
                f'<div class="cmd-panel-v2-dots">'
                f'<span style="background:var(--text-dim);"></span>'
                f'<span style="background:var(--text-dim);"></span>'
                f'<span style="background:var(--text-dim);"></span>'
                f'</div>'
                f'<span class="cmd-panel-v2-label">Suggested Commit Message</span>'
                f'</div>'
                f'<span class="copy-btn-v2" id="copy_msg_btn" onclick="copyToClipboard(\'commit_msg_content\', \'copy_msg_btn\')">'
                f'<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 01-2-2V4a2 2 0 012-2h9a2 2 0 012 2v1"/></svg>'
                f'COPY</span>'
                f'</div>'
                f'<div class="cmd-panel-v2-body" id="commit_msg_content">{escaped_msg}</div>'
                f'</div>', unsafe_allow_html=True)

            # -- Git instructions as numbered steps (v2) --
            git_lines = [l.strip() for l in git_instr.strip().split("\n") if l.strip()]
            steps_html = ""
            cmd_num = 0
            for line in git_lines:
                escaped = html_mod.escape(line)
                if line.startswith("#"):
                    steps_html += f'<div class="git-step-v2"><span class="git-step-v2-num" style="background:transparent;border-color:transparent;color:var(--text-dim);">#</span><span class="git-step-v2-cmd git-step-v2-comment">{escaped}</span></div>'
                else:
                    cmd_num += 1
                    steps_html += f'<div class="git-step-v2"><span class="git-step-v2-num">{cmd_num}</span><span class="git-step-v2-cmd">{escaped}</span></div>'

            st.markdown(
                f'<div class="cmd-panel-v2">'
                f'<div class="cmd-panel-v2-header">'
                f'<div style="display:flex;align-items:center;gap:12px;">'
                f'<div class="cmd-panel-v2-dots">'
                f'<span style="background:var(--text-dim);"></span>'
                f'<span style="background:var(--text-dim);"></span>'
                f'<span style="background:var(--text-dim);"></span>'
                f'</div>'
                f'<span class="cmd-panel-v2-label">Git Commands</span>'
                f'</div>'
                f'<span class="cmd-panel-v2-label" style="color:var(--purple-accent);font-size:0.6rem;background:var(--purple-bg);padding:2px 8px;border-radius:var(--radius-badge);border:1px solid var(--purple-border);">BASH</span>'
                f'</div>'
                f'<div style="padding:12px 20px;" id="git_instr_content">{steps_html}</div>'
                f'</div>', unsafe_allow_html=True)

            # -- Step 3: Confirm hash (active input) --
            st.markdown(
                f'<div class="wf-step-v2 wf-step-v2-active">'
                f'<span class="wf-step-num wf-step-num-active">3</span>'
                f'<div class="wf-step-body">'
                f'<div class="wf-step-title wf-step-title-active">Submit Commit Hash</div>'
                f'<div class="wf-step-desc">After running the git commands above, get your commit hash and paste it below.</div>'
                f'</div>'
                f'<span class="wf-connector wf-connector-active"></span>'
                f'</div>', unsafe_allow_html=True)

            # How to get the hash
            st.markdown(
                '<div style="background:var(--bg-surface);border:1px solid var(--border-subtle);'
                'border-radius:var(--radius-sharp);padding:10px 16px;margin-bottom:12px;">'
                '<div style="font-size:0.68rem;color:var(--text-dim);font-family:JetBrains Mono,monospace;margin-bottom:6px;">'
                '// how to get your commit hash</div>'
                '<div style="font-size:0.78rem;color:var(--text-secondary);line-height:1.6;">'
                'After committing, run: <code style="color:var(--purple-accent);font-family:JetBrains Mono,monospace;'
                'font-size:0.75rem;background:var(--purple-bg);padding:2px 6px;border-radius:var(--radius-badge);">git rev-parse HEAD</code><br>'
                'Or copy the hash from: <code style="color:var(--purple-accent);font-family:JetBrains Mono,monospace;'
                'font-size:0.75rem;background:var(--purple-bg);padding:2px 6px;border-radius:var(--radius-badge);">git log --oneline -1</code>'
                '</div></div>', unsafe_allow_html=True)

            commit_hash = st.text_input(
                "Commit Hash",
                placeholder="Paste commit hash (7-64 hex characters)...",
                max_chars=64,
                help="Must be 7-64 hex characters (0-9, a-f). Get it from: git rev-parse HEAD",
                label_visibility="collapsed")

            # Inline validation feedback
            import re as _re
            hash_val = commit_hash.strip() if commit_hash else ""
            hash_valid = bool(hash_val and len(hash_val) >= 7 and _re.fullmatch(r'[0-9a-fA-F]+', hash_val))
            hash_too_short = bool(hash_val and len(hash_val) < 7)
            hash_bad_chars = bool(hash_val and not _re.fullmatch(r'[0-9a-fA-F]+', hash_val))

            if hash_val:
                if hash_bad_chars:
                    st.markdown(
                        '<div style="color:var(--red-accent);font-size:0.72rem;font-family:JetBrains Mono,monospace;'
                        'margin:-8px 0 8px;display:flex;align-items:center;gap:6px;">'
                        f'<span style="width:12px;height:12px;display:inline-flex;">{ICON_ALERT}</span>'
                        'Invalid characters — commit hash must be hexadecimal (0-9, a-f)</div>',
                        unsafe_allow_html=True)
                elif hash_too_short:
                    st.markdown(
                        f'<div style="color:var(--amber-accent);font-size:0.72rem;font-family:JetBrains Mono,monospace;'
                        f'margin:-8px 0 8px;">'
                        f'{len(hash_val)}/7 characters — need at least 7</div>',
                        unsafe_allow_html=True)
                elif hash_valid:
                    st.markdown(
                        '<div style="color:var(--green-accent);font-size:0.72rem;font-family:JetBrains Mono,monospace;'
                        'margin:-8px 0 8px;display:flex;align-items:center;gap:6px;">'
                        f'<span style="width:12px;height:12px;display:inline-flex;">{ICON_CHECK}</span>'
                        f'Valid format — {len(hash_val)} hex characters</div>',
                        unsafe_allow_html=True)

            role = st.session_state.get("role", "")
            can_write = role in ("researcher", "release_manager", "admin")

            if not can_write:
                st.markdown(
                    f'<div style="background:rgba(239,68,68,0.04);border:1px solid rgba(239,68,68,0.15);'
                    f'border-radius:var(--radius-sharp);padding:10px 16px;margin:4px 0 8px;">'
                    f'<span style="color:var(--red-accent);font-size:0.75rem;font-family:JetBrains Mono,monospace;">'
                    f'// role "{role}" cannot confirm releases — requires researcher, release_manager, or admin</span>'
                    f'</div>',
                    unsafe_allow_html=True)

            # -- Step 4 & 5: Upcoming --
            st.markdown(
                f'<div class="wf-step-v2 wf-step-v2-upcoming">'
                f'<span class="wf-step-num wf-step-num-upcoming">4</span>'
                f'<div class="wf-step-body">'
                f'<div class="wf-step-title wf-step-title-upcoming">Verified</div>'
                f'<div class="wf-step-desc">Commit hash format validated and recorded in audit log</div>'
                f'</div></div>', unsafe_allow_html=True)

            st.markdown(
                f'<div class="wf-step-v2 wf-step-v2-upcoming">'
                f'<span class="wf-step-num wf-step-num-upcoming">5</span>'
                f'<div class="wf-step-body">'
                f'<div class="wf-step-title wf-step-title-upcoming">Published</div>'
                f'<div class="wf-step-desc">Jira epic created, release status set to published, audit event logged</div>'
                f'</div></div>', unsafe_allow_html=True)

            # What happens next
            st.markdown(
                '<div style="font-size:0.7rem;color:var(--text-dim);font-family:JetBrains Mono,monospace;'
                'margin:8px 0 12px;line-height:1.6;">'
                '// on confirm: hash recorded → format validated → jira epic created → status → published<br>'
                '// this action is irreversible — ensure your commit has been pushed to the remote</div>',
                unsafe_allow_html=True)

            if st.button("Confirm Publish", disabled=not (hash_valid and can_write),
                         type="primary", use_container_width=True):
                with st.spinner("Recording confirmation..."):
                    cr = api_post_json(f"/api/releases/{release_id}/confirm",
                                       {"commit_hash": hash_val})
                    if cr.ok:
                        st.session_state._just_confirmed = True
                        st.rerun()
                    else:
                        body = cr.json() if cr.headers.get("content-type", "").startswith("application/json") else {}
                        detail = body.get('detail', cr.text)
                        st.error(f"Confirmation failed: {detail}")
                        st.markdown(
                            '<div style="font-size:0.72rem;color:var(--text-dim);font-family:JetBrains Mono,monospace;'
                            'margin-top:4px;">// check that the commit hash is correct and the release is still pending</div>',
                            unsafe_allow_html=True)

    # -- TAB: Publish Record (published) --
    if is_published:
        with tab_record:
            if conf:
                jira_key = rel.get("jira_epic_key")
                jira_url = rel.get("jira_epic_url")
                jira_title = rel.get("jira_epic_title", "")
                j_status_key, j_label, j_cls = derive_jira_status(rel)
                vr_key, vr_label, vr_cls, vr_desc = derive_verification_status(rel)

                # Finalization timeline — all steps completed
                steps_data = [
                    ("Prepared", f"Release v{rel['version']} prepared with {n_rules} rules ({changes_str})"),
                    ("Committed", "User executed git commands manually in their terminal (human-owned)"),
                    ("Hash Submitted", f"Commit hash provided by {conf['confirmed_by']} on {fmt_date(conf['confirmed_at'])}"),
                    ("Verified", f"{vr_label} — {vr_desc}"),
                ]
                # Jira step — reflect actual outcome
                if jira_key:
                    steps_data.append(("Jira Epic Created", f"{jira_key} — {jira_title or 'epic created'}"))
                elif j_status_key == "stub":
                    steps_data.append(("Jira Epic", "Stub mode — no Jira instance configured"))
                else:
                    steps_data.append(("Jira Epic", "Creation failed or not attempted"))
                steps_data.append(("Published", f"Finalized on {fmt_date(conf['confirmed_at'])}"))

                for step_label, step_desc in steps_data:
                    is_jira_missing = "Jira" in step_label and not jira_key
                    step_state = "wf-step-v2-upcoming" if is_jira_missing and j_status_key in ("stub", "failed") else "wf-step-v2-done"
                    num_state = "wf-step-num-upcoming" if is_jira_missing and j_status_key in ("stub", "failed") else "wf-step-num-done"
                    title_state = "wf-step-title-upcoming" if is_jira_missing and j_status_key in ("stub", "failed") else "wf-step-title-done"
                    icon = ICON_ALERT if is_jira_missing and j_status_key == "failed" else (ICON_CLOCK if is_jira_missing else ICON_CHECK)
                    st.markdown(
                        f'<div class="wf-step-v2 {step_state}">'
                        f'<span class="wf-step-num {num_state}" style="{"color:var(--amber-accent);" if is_jira_missing else ""}">{icon}</span>'
                        f'<div class="wf-step-body">'
                        f'<div class="wf-step-title {title_state}">{step_label}</div>'
                        f'<div class="wf-step-desc">{step_desc}</div>'
                        f'</div>'
                        f'<span class="wf-connector wf-connector-done"></span>'
                        f'</div>', unsafe_allow_html=True)

                # --- Commit Verification Record ---
                st.markdown('<div class="sec">Commit Verification Record</div>', unsafe_allow_html=True)
                vd = conf.get("verification_details", {})
                provider_name = vd.get("provider", "stub")
                provider_msg = vd.get("provider_message", "") or "—"
                is_stub = vd.get("provider_stub", True)
                outcome = vd.get("outcome", "")
                submitted_at = vd.get("submitted_at", "")
                hash_len = vd.get("hash_length", len(conf["commit_hash"]))
                trust_note = vd.get("trust_boundary", "Commit was performed manually by the user.")

                # Verification status badge
                vr_badge_html = f'<span class="badge badge-{vr_cls}" style="font-size:0.58rem;">{vr_label}</span>'

                st.markdown(
                    f'<div class="release-summary">'
                    f'<div class="release-summary-row"><span class="release-summary-key">Commit Hash</span>'
                    f'<span class="release-summary-val">{conf["commit_hash"]}</span></div>'
                    f'<div class="release-summary-row"><span class="release-summary-key">Hash Length</span>'
                    f'<span class="release-summary-val">{hash_len} characters</span></div>'
                    f'<div class="release-summary-row"><span class="release-summary-key">Submitted by</span>'
                    f'<span class="release-summary-val">{conf["confirmed_by"]}</span></div>'
                    f'<div class="release-summary-row"><span class="release-summary-key">Submitted at</span>'
                    f'<span class="release-summary-val">{fmt_date(conf["confirmed_at"])}</span></div>'
                    f'<div class="release-summary-row"><span class="release-summary-key">Verification Status</span>'
                    f'<span class="release-summary-val">{vr_badge_html}</span></div>'
                    f'<div class="release-summary-row"><span class="release-summary-key">Verification Method</span>'
                    f'<span class="release-summary-val">{verification_label(conf)}</span></div>'
                    f'<div class="release-summary-row"><span class="release-summary-key">Provider</span>'
                    f'<span class="release-summary-val">{provider_name}{"  (stub)" if is_stub else ""}</span></div>'
                    f'<div class="release-summary-row"><span class="release-summary-key">Provider Message</span>'
                    f'<span class="release-summary-val" style="font-family:Inter,sans-serif;font-weight:400;font-size:0.78rem;">{provider_msg}</span></div>'
                    f'<div style="padding:6px 0 2px;font-size:0.65rem;color:var(--text-dim);font-family:JetBrains Mono,monospace;">'
                    f'// {trust_note}</div>'
                    f'</div>', unsafe_allow_html=True)

                # --- Jira Record ---
                st.markdown('<div class="sec">Jira Integration Record</div>', unsafe_allow_html=True)
                if jira_key:
                    jira_url_display = jira_url or "—"
                    st.markdown(
                        f'<div class="release-summary" style="border-left:2px solid var(--indigo-accent);">'
                        f'<div class="release-summary-row"><span class="release-summary-key">Status</span>'
                        f'<span class="release-summary-val"><span class="badge badge-published" style="font-size:0.58rem;">CREATED</span></span></div>'
                        f'<div class="release-summary-row"><span class="release-summary-key">Epic Key</span>'
                        f'<span class="release-summary-val">{jira_key}</span></div>'
                        f'<div class="release-summary-row"><span class="release-summary-key">Title</span>'
                        f'<span class="release-summary-val" style="font-family:Inter,sans-serif;">{jira_title or "\u2014"}</span></div>'
                        f'<div class="release-summary-row"><span class="release-summary-key">URL</span>'
                        f'<span class="release-summary-val" style="font-size:0.72rem;">{jira_url_display}</span></div>'
                        f'<div class="release-summary-row"><span class="release-summary-key">Trigger</span>'
                        f'<span class="release-summary-val">On commit confirmation (automatic)</span></div>'
                        f'</div>', unsafe_allow_html=True)
                else:
                    # Jira was not created — show structured explanation
                    st.markdown(
                        f'<div class="release-summary" style="border-left:2px solid var(--amber-accent);">'
                        f'<div class="release-summary-row"><span class="release-summary-key">Status</span>'
                        f'<span class="release-summary-val"><span class="badge badge-{j_cls}" style="font-size:0.58rem;">'
                        f'{"STUB MODE" if j_status_key == "stub" else "FAILED"}</span></span></div>'
                        f'<div class="release-summary-row"><span class="release-summary-key">Reason</span>'
                        f'<span class="release-summary-val" style="font-family:Inter,sans-serif;font-weight:400;">'
                        f'{"Jira integration is in stub mode — no JIRA_API_TOKEN configured in backend environment" if j_status_key == "stub" else "Jira epic creation was attempted but failed — check backend logs"}'
                        f'</span></div>'
                        f'<div class="release-summary-row"><span class="release-summary-key">Resolution</span>'
                        f'<span class="release-summary-val" style="font-family:Inter,sans-serif;font-weight:400;">'
                        f'{"Configure JIRA_API_TOKEN, JIRA_BASE_URL, and JIRA_PROJECT_KEY in backend env to enable" if j_status_key == "stub" else "Retry by re-running the confirm flow or contact admin"}'
                        f'</span></div>'
                        f'</div>', unsafe_allow_html=True)

                # --- Jira Payload Preview (what would be sent) ---
                type_label = "Sprint Release" if rel["release_type"] == "sprint" else "Hot Fix"
                with st.expander("Jira Epic Payload Preview"):
                    st.markdown(
                        '<div style="font-size:0.68rem;color:var(--text-dim);font-family:JetBrains Mono,monospace;'
                        'margin-bottom:8px;">// structured data that was or would be sent to Jira</div>',
                        unsafe_allow_html=True)
                    payload_lines = (
                        f'project_key: $JIRA_PROJECT_KEY\n'
                        f'issue_type:  Epic\n'
                        f'severity:    SEV-3 (always)\n'
                        f'summary:     [Detection] {type_label} v{rel["version"]}\n'
                        f'---\n'
                        f'version:     {rel["version"]}\n'
                        f'type:        {type_label}\n'
                        f'rules:       {n_rules}\n'
                        f'commit:      {conf["commit_hash"]}\n'
                        f'confirmed:   {conf["confirmed_by"]}\n'
                    )
                    st.code(payload_lines, language="yaml")

                # --- Release Audit Trail ---
                st.markdown('<div class="sec">Release Audit Trail</div>', unsafe_allow_html=True)
                ar = api_get("/api/history/audit?entity_type=release&limit=30")
                if ar.ok:
                    all_audit = ar.json()
                    rel_audit = [e for e in all_audit if e.get("entity_id") == release_id]
                    if rel_audit:
                        for entry in rel_audit:
                            action_raw = entry["action"]
                            action = action_raw.replace("_", " ")
                            actor = entry.get("actor", "?")
                            ts = entry["created_at"][:19].replace("T", " ")
                            details = entry.get("details", {})
                            dot_color, _icon = audit_event_style(action_raw)
                            # Show key details inline
                            detail_parts = []
                            if details.get("commit_hash"):
                                detail_parts.append(f'hash: {details["commit_hash"][:10]}')
                            if details.get("verification_method"):
                                detail_parts.append(f'method: {details["verification_method"]}')
                            if details.get("epic_key"):
                                detail_parts.append(f'epic: {details["epic_key"]}')
                            if "stub" in details:
                                detail_parts.append("stub" if details["stub"] else "live")
                            detail_html = (
                                f'<span style="color:var(--text-dim);font-size:0.62rem;font-family:JetBrains Mono,monospace;'
                                f'margin-left:8px;">{" · ".join(detail_parts)}</span>'
                            ) if detail_parts else ""

                            st.markdown(
                                f'<div class="activity-item">'
                                f'<span class="activity-dot" style="background:{dot_color};"></span>'
                                f'<span class="activity-text"><b style="color:var(--text-primary);">{actor}</b> {action}{detail_html}</span>'
                                f'<span class="activity-time">{ts}</span>'
                                f'</div>', unsafe_allow_html=True)
                    else:
                        st.markdown(
                            '<div style="color:var(--text-dim);font-size:0.72rem;font-family:JetBrains Mono,monospace;'
                            'padding:8px 0;">// no audit entries found for this release</div>',
                            unsafe_allow_html=True)
            else:
                st.markdown(
                    '<div style="background:rgba(234,179,8,0.04);border:1px solid rgba(234,179,8,0.15);'
                    'border-radius:var(--radius-sharp);padding:16px 20px;margin:8px 0;text-align:center;">'
                    '<div style="color:var(--amber-accent);font-size:0.82rem;font-weight:600;margin-bottom:4px;">'
                    'No Confirmation Record</div>'
                    '<div style="color:var(--text-dim);font-size:0.75rem;">'
                    'This release is marked as published but has no confirmation record. '
                    'This may indicate it was published via a legacy process or seed data.</div>'
                    '</div>', unsafe_allow_html=True)

    # -- TAB: Changes --
    with tab_changes:
        if diff and diff.get("entries"):
            entries = diff["entries"]
            n_added = sum(1 for e in entries if e["change_type"] == "added")
            n_modified = sum(1 for e in entries if e["change_type"] == "modified")
            n_removed = sum(1 for e in entries if e["change_type"] == "removed")
            n_unchanged = len(items) - n_added - n_modified - n_removed
            prev = diff.get("previous_version")
            if prev:
                st.caption(f"Compared to v{prev}")
            st.markdown(
                f'<div class="diff-summary">'
                f'<span class="diff-chip diff-added">+{n_added} added</span>'
                f'<span class="diff-chip diff-modified">~{n_modified} modified</span>'
                f'<span class="diff-chip diff-removed">&minus;{n_removed} removed</span>'
                f'<span class="diff-chip diff-unchanged">{n_unchanged} unchanged</span>'
                f'</div>',
                unsafe_allow_html=True)

        changed = [i for i in items if i.get("change_type") in ("added", "modified", "removed")]
        unch = [i for i in items if i.get("change_type") not in ("added", "modified", "removed")]

        if changed:
            st.markdown(f'<div class="sec">Changed Rules ({len(changed)})</div>', unsafe_allow_html=True)
            for item in changed:
                ct = item.get("change_type", "")
                st.markdown(
                    f'<div class="rule-item">'
                    f'{change_sym(ct)}'
                    f'<span class="rule-name">{item["rule_name"]}</span>'
                    f'<span class="rule-fmt">{item["rule_format"]}</span>'
                    f'<span style="color:var(--text-dim);font-size:0.75rem;margin-left:auto;font-family:JetBrains Mono,monospace;">{ct}</span>'
                    f'</div>', unsafe_allow_html=True)

        if unch:
            with st.expander(f"Unchanged rules ({len(unch)})"):
                for item in unch:
                    st.markdown(
                        f'<div class="rule-item">'
                        f'{change_sym("unchanged")}'
                        f'<span class="rule-name">{item["rule_name"]}</span>'
                        f'<span class="rule-fmt">{item["rule_format"]}</span>'
                        f'</div>', unsafe_allow_html=True)

        if not changed and not unch:
            st.caption("No rules in this release.")

    # -- TAB: Details --
    with tab_meta:
        if rel.get("ai_summary"):
            st.markdown('<div class="sec">AI Summary</div>', unsafe_allow_html=True)
            st.markdown(
                '<div style="font-size:0.72rem;color:var(--text-dim);font-family:JetBrains Mono,monospace;margin-bottom:8px;">'
                '// generated from deterministic release data</div>',
                unsafe_allow_html=True)
            st.markdown(rel["ai_summary"])

        vp = meta.get("version_proposal")
        if vp:
            st.markdown('<div class="sec">Version Proposal</div>', unsafe_allow_html=True)
            st.markdown(
                f'<div class="release-summary">'
                f'<div class="release-summary-row"><span class="release-summary-key">Previous</span>'
                f'<span class="release-summary-val">{vp.get("current_version") or "none"}</span></div>'
                f'<div class="release-summary-row"><span class="release-summary-key">Proposed</span>'
                f'<span class="release-summary-val">{vp.get("proposed_version")}</span></div>'
                f'<div class="release-summary-row"><span class="release-summary-key">Reasoning</span>'
                f'<span class="release-summary-val" style="font-family:Inter,sans-serif;font-weight:400;">{vp.get("reasoning", "")}</span></div>'
                f'</div>', unsafe_allow_html=True)

        pe = meta.get("parse_errors")
        if pe:
            st.markdown('<div class="sec">Parse Warnings</div>', unsafe_allow_html=True)
            for err in pe:
                st.warning(err)


# ---------------------------------------------------------------------------
# History
# ---------------------------------------------------------------------------

def history_page():
    page_header("Release History", "// archive of all detection rule releases")

    fc1, fc2, fc3, fc4 = st.columns([1, 1, 1, 1])
    with fc1:
        months = st.selectbox("Time Range", [3, 6, 12], index=1,
                              format_func=lambda x: f"Last {x} months",
                              key="h_months_sel")
    with fc2:
        h_type = st.selectbox("Type", ["All Types", "Sprint", "Hot Fix"], key="h_type_sel")
    with fc3:
        h_status = st.selectbox("Status", ["All Statuses", "Published", "Awaiting Commit", "Draft", "Failed"],
                                key="h_status_sel")
    with fc4:
        st.markdown("<div style='height:1.6rem'></div>", unsafe_allow_html=True)
        apply_clicked = st.button("Apply filters", type="primary", use_container_width=True, key="h_apply")

    # Persist applied filter values separately so the page only re-queries on Apply
    if apply_clicked or "h_applied" not in st.session_state:
        st.session_state["h_applied"] = {
            "months": months,
            "h_type": h_type,
            "h_status": h_status,
        }

    applied = st.session_state["h_applied"]
    months   = applied["months"]
    h_type   = applied["h_type"]
    h_status = applied["h_status"]

    resp = api_get(f"/api/history/releases?months={months}")
    if not resp.ok:
        st.error("Failed to load history")
        return
    releases = resp.json()

    if h_type == "Sprint":
        releases = [x for x in releases if x["release_type"] == "sprint"]
    elif h_type == "Hot Fix":
        releases = [x for x in releases if x["release_type"] == "hot_fix"]
    if h_status == "Published":
        releases = [x for x in releases if x["status"] == "published"]
    elif h_status == "Awaiting Commit":
        releases = [x for x in releases if x["status"] == "pending_publish"]
    elif h_status == "Draft":
        releases = [x for x in releases if x["status"] == "draft"]
    elif h_status == "Failed":
        releases = [x for x in releases if x["status"] == "failed"]

    if not releases:
        st.markdown(
            '<div class="empty-state">'
            '<div class="empty-state-title">No releases match these filters</div>'
            '<div class="empty-state-sub">Try extending the time range or changing filter settings</div>'
            '</div>', unsafe_allow_html=True)
        return

    pub_count = sum(1 for x in releases if x["status"] == "published")
    pend_count = sum(1 for x in releases if x["status"] == "pending_publish")
    fail_count = sum(1 for x in releases if x["status"] == "failed")
    total_rules = sum(x.get("item_count", 0) for x in releases)

    mc1, mc2, mc3, mc4 = st.columns(4)
    with mc1:
        st.markdown(
            f'<div class="cyber-metric" style="--metric-color:var(--purple-accent);">'
            f'<div class="cyber-metric-value">{len(releases)}</div>'
            f'<div class="cyber-metric-label"><span class="cyber-metric-dot dot-indigo"></span>Total</div>'
            f'</div>', unsafe_allow_html=True)
    with mc2:
        st.markdown(
            f'<div class="cyber-metric" style="--metric-color:var(--green-accent);">'
            f'<div class="cyber-metric-value">{pub_count}</div>'
            f'<div class="cyber-metric-label"><span class="cyber-metric-dot dot-green"></span>Published</div>'
            f'</div>', unsafe_allow_html=True)
    with mc3:
        st.markdown(
            f'<div class="cyber-metric" style="--metric-color:var(--amber-accent);">'
            f'<div class="cyber-metric-value">{pend_count}</div>'
            f'<div class="cyber-metric-label"><span class="cyber-metric-dot dot-amber"></span>Awaiting Commit</div>'
            f'</div>', unsafe_allow_html=True)
    with mc4:
        st.markdown(
            f'<div class="cyber-metric" style="--metric-color:var(--red-accent);">'
            f'<div class="cyber-metric-value">{fail_count}</div>'
            f'<div class="cyber-metric-label"><span class="cyber-metric-dot dot-red"></span>Failed</div>'
            f'</div>', unsafe_allow_html=True)

    st.markdown('<div class="sec">Timeline</div>', unsafe_allow_html=True)
    for rel in releases:
        accent = ("card-accent-pending" if rel["status"] == "pending_publish" else
                  ("card-accent-hotfix" if rel["release_type"] == "hot_fix" else
                   ("card-accent-failed" if rel["status"] == "failed" else "")))
        col1, col2 = st.columns([6, 1])
        with col1:
            jira = rel.get("jira_epic_key") or ""
            jira_html = f'<span style="font-family:JetBrains Mono,monospace;font-size:0.65rem;color:var(--text-dim);margin-left:6px;">{jira}</span>' if jira else ""
            st.markdown(
                f'<div class="card {accent}" style="display:flex;align-items:center;justify-content:space-between;">'
                f'<div>'
                f'<b style="color:var(--text-primary);font-family:JetBrains Mono,monospace;">v{rel["version"]}</b>'
                f'&nbsp;&nbsp;{status_badge(rel["status"], rel)}&nbsp;{type_badge(rel["release_type"])}{jira_html}'
                f'&nbsp;&nbsp;<span style="color:var(--text-secondary);font-size:0.78rem;">'
                f'{rel["item_count"]} rules &middot; {rel.get("created_by","?")}</span>'
                f'</div>'
                f'<span style="color:var(--text-dim);font-size:0.75rem;font-family:JetBrains Mono,monospace;">{fmt_date(rel["created_at"])}</span>'
                f'</div>', unsafe_allow_html=True)
        with col2:
            if st.button("Open", key=f"h_{rel['id']}", use_container_width=True):
                nav_to("release_detail", release_id=rel["id"])

    # Audit log — styled consistently with dashboard activity feed
    st.markdown('<div class="sec">Audit Log</div>', unsafe_allow_html=True)
    ar = api_get("/api/history/audit?limit=30")
    if ar.ok:
        audit_entries = ar.json()
        if not audit_entries:
            st.markdown(
                '<div style="color:var(--text-dim);font-size:0.78rem;padding:16px 0;text-align:center;">'
                '<span style="font-family:JetBrains Mono,monospace;color:var(--purple-accent);opacity:0.4;">&#8226;</span>'
                'no audit entries</div>', unsafe_allow_html=True)
        for entry in audit_entries:
            action = entry["action"].replace("_", " ")
            actor = entry.get("actor", "?")
            ts = entry["created_at"][:19].replace("T", " ")
            dot_color, _icon = audit_event_style(entry["action"])
            st.markdown(
                f'<div class="activity-item">'
                f'<span class="activity-dot" style="background:{dot_color};"></span>'
                f'<span class="activity-text"><b style="color:var(--text-primary);">{actor}</b> {action}</span>'
                f'<span class="activity-time">{ts}</span>'
                f'</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Compare — "Diff Workspace" layout from Stitch
# ---------------------------------------------------------------------------

def compare_page():
    page_header("Compare Releases", "// diff console — baseline vs target comparison")

    resp = api_get("/api/releases/?limit=50")
    if not resp.ok:
        st.error("Failed to load releases")
        return
    releases = resp.json()

    if len(releases) < 2:
        st.markdown(
            '<div class="empty-state">'
            '<div class="empty-state-title">Not enough releases to compare</div>'
            '<div class="empty-state-sub">Create at least two releases first</div>'
            '</div>', unsafe_allow_html=True)
        return

    opts = []
    id_map = {}
    for rel in releases:
        label = (f'v{rel["version"]}  \u2014  '
                 f'{rel["status"].replace("_"," ").title()}  \u2014  '
                 f'{rel["item_count"]} rules  ({fmt_date(rel["created_at"])})')
        opts.append(label)
        id_map[label] = rel

    # --- Selector row ---
    col1, col_arrow, col2 = st.columns([5, 1, 5])
    with col1:
        st.markdown('<span style="font-size:0.62rem;font-family:JetBrains Mono,monospace;'
                    'text-transform:uppercase;letter-spacing:0.12em;color:var(--indigo-accent);'
                    'font-weight:700;">Baseline</span>', unsafe_allow_html=True)
        a_label = st.selectbox("Baseline", opts, index=min(1, len(opts) - 1),
                               key="cmp_a", label_visibility="collapsed")
    with col_arrow:
        st.markdown('<div class="cmp-arrow" style="padding-top:22px;">\u2192</div>', unsafe_allow_html=True)
    with col2:
        st.markdown('<span style="font-size:0.62rem;font-family:JetBrains Mono,monospace;'
                    'text-transform:uppercase;letter-spacing:0.12em;color:var(--green-accent);'
                    'font-weight:700;">Target</span>', unsafe_allow_html=True)
        b_label = st.selectbox("Target", opts, index=0,
                               key="cmp_b", label_visibility="collapsed")

    rel_a = id_map[a_label]
    rel_b = id_map[b_label]

    if rel_a["id"] == rel_b["id"]:
        st.info("Select two different releases to compare.")
        return

    cache_key = f'{rel_a["id"]}_{rel_b["id"]}'
    if st.session_state.get("_cmp_cache_key") != cache_key:
        st.session_state.pop("compare_result", None)
        st.session_state._cmp_cache_key = cache_key

    if st.button("Run Comparison", type="primary", use_container_width=True):
        with st.spinner("Computing diff..."):
            cr = api_get(f'/api/compare/{rel_a["id"]}/{rel_b["id"]}')
            if not cr.ok:
                st.error("Compare failed")
                return
            st.session_state.compare_result = cr.json()
            st.rerun()

    result = st.session_state.get("compare_result")
    if not result:
        return

    ra = result["release_a"]
    rb = result["release_b"]
    n_added = len(result["added"])
    n_mod = len(result["modified"])
    n_rem = len(result["removed"])
    n_total = n_added + n_mod + n_rem

    # --- Summary bar ---
    st.markdown(
        f'<div class="cmp-summary-bar">'
        f'<span class="sum-icon">\u25B6</span>'
        f'v{ra["version"]} \u2192 v{rb["version"]} &mdash; '
        f'<span style="color:var(--green-accent);">+{n_added}</span>&nbsp;'
        f'<span style="color:var(--amber-accent);">~{n_mod}</span>&nbsp;'
        f'<span style="color:var(--red-accent);">-{n_rem}</span>&nbsp;'
        f'({n_total} total changes)'
        f'</div>', unsafe_allow_html=True)

    # --- Version header cards (enriched) ---
    def _cmp_card(role_label, role_cls, r):
        jira = r.get("jira_epic_key")
        jira_html = f'<span class="cmp-meta-item" style="font-family:JetBrains Mono,monospace;font-size:0.68rem;color:var(--indigo-accent);">{jira}</span>' if jira else ""
        created_by = r.get("created_by", "")
        by_html = f'<span class="cmp-meta-item" style="color:var(--text-dim);">{created_by}</span>' if created_by else ""
        return (
            f'<div class="cmp-header {role_cls}">'
            f'<div class="cmp-label">{role_label}</div>'
            f'<div class="cmp-version">v{r["version"]}</div>'
            f'<div class="cmp-meta">'
            f'<span class="cmp-meta-item">{status_badge(r["status"])}</span>'
            f'<span class="cmp-meta-item">{type_badge(r["release_type"])}</span>'
            f'<span class="cmp-meta-item" style="color:var(--text-dim);">{r["item_count"]} rules</span>'
            f'{jira_html}'
            f'</div>'
            f'<div class="cmp-meta" style="margin-top:4px;">'
            f'<span class="cmp-meta-item" style="color:var(--text-dim);">{fmt_date(r["created_at"])}</span>'
            f'{by_html}'
            f'</div>'
            f'</div>'
        )

    st.markdown("")
    hc1, hc2 = st.columns(2)
    with hc1:
        st.markdown(_cmp_card("Baseline", "cmp-baseline", ra), unsafe_allow_html=True)
    with hc2:
        st.markdown(_cmp_card("Target", "cmp-target", rb), unsafe_allow_html=True)

    # --- Diff stat chips ---
    st.markdown(
        f'<div style="display:flex;gap:8px;margin:16px 0 8px;">'
        f'<div class="diff-stat-chip stat-added">+ {n_added} Added</div>'
        f'<div class="diff-stat-chip stat-modified">~ {n_mod} Modified</div>'
        f'<div class="diff-stat-chip stat-removed">&minus; {n_rem} Removed</div>'
        f'</div>', unsafe_allow_html=True)

    if n_total == 0:
        st.markdown(
            '<div class="empty-state" style="margin-top:24px;">'
            '<div class="empty-state-title">Identical rule sets</div>'
            '<div class="empty-state-sub">No differences found between these releases</div>'
            '</div>', unsafe_allow_html=True)
        return

    # --- Diff sections (grouped panels) ---
    def _render_diff_section(section_type, items, sym, is_item_out=True):
        """Render a collapsible diff section panel."""
        if not items:
            return
        label_map = {"added": "Added", "modified": "Modified", "removed": "Removed"}
        icon_map = {"added": "+", "modified": "~", "removed": "\u2212"}
        rows = ""
        for item in items:
            name = item["rule_name"]
            fmt = item.get("rule_format", item.get("format", ""))
            fmt_html = f'<span class="rule-fmt">{fmt}</span>' if fmt else ""
            # Show hash snippet for modified items
            hash_html = ""
            if section_type == "modified" and item.get("old_hash") and item.get("new_hash"):
                old_h = item["old_hash"][:8]
                new_h = item["new_hash"][:8]
                hash_html = (f'<span class="diff-rule-hash">'
                             f'{old_h} \u2192 {new_h}</span>')
            elif is_item_out and item.get("content_hash"):
                hash_html = f'<span class="diff-rule-hash">{item["content_hash"][:8]}</span>'
            rows += (
                f'<div class="diff-rule rule-{section_type}">'
                f'<div class="diff-rule-indicator">{icon_map[section_type]}</div>'
                f'<div class="diff-rule-name">{name}</div>'
                f'{fmt_html}'
                f'{hash_html}'
                f'</div>'
            )
        st.markdown(
            f'<div class="diff-section section-{section_type}">'
            f'<div class="diff-section-header">'
            f'<div class="diff-section-title">{icon_map[section_type]} {label_map[section_type]}</div>'
            f'<div class="diff-section-count">{len(items)}</div>'
            f'</div>'
            f'<div class="diff-section-body">{rows}</div>'
            f'</div>', unsafe_allow_html=True)

    _render_diff_section("added", result["added"], "+", is_item_out=True)
    _render_diff_section("modified", result["modified"], "~", is_item_out=False)
    _render_diff_section("removed", result["removed"], "\u2212", is_item_out=True)


# ---------------------------------------------------------------------------
# Admin
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# Statistics Page
# ---------------------------------------------------------------------------

def statistics_page():
    page_header("Statistics", "// release intelligence & detection analytics")

    import plotly.graph_objects as go

    # ── Palette & layout helpers ─────────────────────────────────────────────
    C_PURPLE = "#7C3AED"
    C_INDIGO = "#6366F1"
    C_TEAL   = "#0D9488"
    C_AMBER  = "#D97706"
    C_BLUE   = "#2563EB"
    C_ROSE   = "#E11D48"
    C_GREEN  = "#16A34A"
    C_SLATE  = "#475569"
    BG       = "#FFFFFF"
    GRID     = "rgba(0,0,0,0.06)"
    FONT     = "#374151"
    SEQ      = [C_PURPLE, C_INDIGO, C_TEAL, C_AMBER, C_BLUE, C_ROSE, C_GREEN, C_SLATE]

    def _base_layout(height=260, t=16, b=40, l=10, r=10):
        return dict(
            height=height,
            margin=dict(l=l, r=r, t=t, b=b),
            paper_bgcolor=BG,
            plot_bgcolor=BG,
            font=dict(family="Inter", color=FONT, size=11),
            showlegend=False,
        )

    def _no_data_fig(height=200):
        fig = go.Figure()
        fig.add_annotation(
            text="No data for this period",
            x=0.5, y=0.5, showarrow=False, xref="paper", yref="paper",
            font=dict(size=13, color="#9CA3AF"),
        )
        fig.update_layout(**_base_layout(height=height, t=10, b=10))
        return fig

    # ── Section label helper ─────────────────────────────────────────────────
    def _section(title, subtitle=""):
        sub = f'<span style="font-size:0.78rem;color:#6B7280;font-weight:400;margin-left:0.6rem;">{subtitle}</span>' if subtitle else ""
        st.markdown(
            f'<div style="margin:1.6rem 0 0.7rem;padding-bottom:0.4rem;border-bottom:2px solid #E5E7EB;">'
            f'<span style="font-size:1rem;font-weight:700;color:#1F2937;text-transform:uppercase;letter-spacing:0.06em;">{title}</span>'
            f'{sub}</div>',
            unsafe_allow_html=True,
        )

    # ── Period selector ──────────────────────────────────────────────────────
    col_hdr, col_period = st.columns([3, 1])
    with col_period:
        months = st.selectbox(
            "Period", [3, 6, 12], index=2,
            format_func=lambda m: f"Last {m} months", key="stats_months",
        )

    # ── Fetch all data ───────────────────────────────────────────────────────
    try:
        ov    = api_get(f"/api/statistics/overview?months={months}").json()
        rot   = api_get(f"/api/statistics/rules-over-time?months={months}").json()
        bfmt  = api_get(f"/api/statistics/by-format?months={months}").json()
        btyp  = api_get(f"/api/statistics/by-type?months={months}").json()
        bsta  = api_get(f"/api/statistics/by-status?months={months}").json()
        cont  = api_get(f"/api/statistics/contributors?months={months}").json()
        eng   = api_get("/api/statistics/by-engine?days=91").json()
    except Exception as e:
        st.error(f"Failed to load statistics: {e}")
        return

    # Ensure lists (guard against None/error responses)
    rot   = rot  if isinstance(rot,  list) else []
    bfmt  = bfmt if isinstance(bfmt, list) else []
    btyp  = btyp if isinstance(btyp, list) else []
    bsta  = bsta if isinstance(bsta, list) else []
    cont  = cont if isinstance(cont, list) else []
    eng   = eng  if isinstance(eng,  list) else []

    # ── Derived values ───────────────────────────────────────────────────────
    pending   = sum(d.get("count", 0) for d in bsta if d.get("status", "") != "published")
    hot_fixes = sum(d.get("count", 0) for d in btyp if d.get("type", "") == "hot_fix")

    # ── ① KPI Summary Strip ─────────────────────────────────────────────────
    k1, k2, k3, k4, k5 = st.columns(5)
    num_css = "font-size:2rem;font-weight:800;color:{color};line-height:1;"
    lbl_css = ("font-size:0.68rem;color:{lbl};margin-top:0.35rem;font-weight:600;"
               "text-transform:uppercase;letter-spacing:0.06em;")

    def _kpi(col, value, label, color, attention=False):
        bg    = "#FFFBEB" if attention and value > 0 else "#FFFFFF"
        border = f"2px solid {C_AMBER}" if attention and value > 0 else "1px solid #E5E7EB"
        lbl_color = "#92400E" if attention and value > 0 else "#6B7280"
        with col:
            st.markdown(
                f'<div style="background:{bg};border:{border};border-radius:10px;'
                f'padding:1.1rem 1.3rem;box-shadow:0 1px 4px rgba(0,0,0,0.06);">'
                f'<div style="{num_css.format(color=color)}">{value}</div>'
                f'<div style="{lbl_css.format(lbl=lbl_color)}">{label}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

    _kpi(k1, ov.get("total_releases",   0), "Total Releases",    C_INDIGO)
    _kpi(k2, ov.get("published_releases", 0), "Published",        C_TEAL)
    _kpi(k3, pending,                         "Pending Publish",  C_AMBER, attention=True)
    _kpi(k4, ov.get("total_rules",       0), "Rules Published",  C_PURPLE)
    _kpi(k5, ov.get("contributors_count", 0), "Contributors",     C_BLUE)

    # ── ① b  Donut overview strip ────────────────────────────────────────────
    st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
    dcol_status, dcol_type, dcol_fmt = st.columns(3)

    def _donut(fig_col, slices, title):
        """slices = [(label, value, hex_color), ...]"""
        labels  = [s[0] for s in slices]
        values  = [s[1] for s in slices]
        colors  = [s[2] for s in slices]
        total   = sum(values)
        if total == 0:
            fig = go.Figure()
            fig.add_annotation(text="No data", x=0.5, y=0.5, showarrow=False,
                               xref="paper", yref="paper",
                               font=dict(size=12, color="#9CA3AF"))
        else:
            fig = go.Figure(go.Pie(
                labels=labels, values=values,
                hole=0.62,
                marker=dict(colors=colors, line=dict(color="#FFFFFF", width=3)),
                textinfo="none",
                hovertemplate="<b>%{label}</b><br>%{value} · %{percent}<extra></extra>",
                direction="clockwise",
                sort=False,
            ))
            fig.add_annotation(
                text=f"<b>{total}</b>",
                x=0.5, y=0.55, showarrow=False, xref="paper", yref="paper",
                font=dict(size=20, color=FONT, family="Inter"),
            )
            fig.add_annotation(
                text="total",
                x=0.5, y=0.38, showarrow=False, xref="paper", yref="paper",
                font=dict(size=10, color="#9CA3AF", family="Inter"),
            )
        fig.update_layout(
            height=220,
            margin=dict(l=0, r=0, t=30, b=0),
            paper_bgcolor=BG,
            font=dict(family="Inter", color=FONT, size=11),
            title=dict(text=title, font=dict(size=11, color="#6B7280", family="Inter"),
                       x=0.5, xanchor="center", y=0.97),
            showlegend=True,
            legend=dict(
                orientation="v", x=1.0, y=0.5,
                xanchor="left", yanchor="middle",
                font=dict(size=11), bgcolor="rgba(0,0,0,0)",
                itemsizing="constant",
            ),
        )
        with fig_col:
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    # Build status slices with semantic colors
    status_color_map = {
        "published":      C_TEAL,
        "pending_publish": C_AMBER,
        "draft":          C_SLATE,
        "failed":         C_ROSE,
    }
    status_slices = [
        (d.get("status","").replace("_"," ").title(),
         d.get("count", 0),
         status_color_map.get(d.get("status",""), C_INDIGO))
        for d in sorted(bsta, key=lambda x: x.get("count",0), reverse=True)
    ]
    _donut(dcol_status, status_slices, "Release Status")

    # Build type slices
    type_color_map = {"sprint": C_INDIGO, "hot_fix": C_ROSE, "patch": C_TEAL}
    type_slices = [
        (d.get("type","").replace("_"," ").title(),
         d.get("count", 0),
         type_color_map.get(d.get("type",""), C_SLATE))
        for d in sorted(btyp, key=lambda x: x.get("count",0), reverse=True)
    ]
    _donut(dcol_type, type_slices, "Release Type")

    # Build format slices
    fmt_colors = [C_PURPLE, C_INDIGO, C_TEAL, C_AMBER, C_BLUE]
    fmt_sorted  = sorted(bfmt, key=lambda x: x.get("count", 0), reverse=True)
    fmt_slices  = [
        (d.get("format","").upper(), d.get("count", 0), fmt_colors[i % len(fmt_colors)])
        for i, d in enumerate(fmt_sorted)
    ]
    _donut(dcol_fmt, fmt_slices, "Rule Format")

    # ── ② Trend — Rules Published Over Time ─────────────────────────────────
    _section("Release Trend", f"rules published per month · last {months} months")

    if rot:
        periods = [d.get("period", "") for d in rot]
        counts  = [d.get("count",  0)  for d in rot]
        fig_trend = go.Figure(go.Scatter(
            x=periods, y=counts,
            mode="lines+markers",
            fill="tozeroy",
            line=dict(color=C_PURPLE, width=2.5),
            fillcolor="rgba(124,58,237,0.10)",
            marker=dict(size=7, color=C_PURPLE, line=dict(color="#FFFFFF", width=2)),
            hovertemplate="<b>%{x}</b><br>Rules: %{y}<extra></extra>",
        ))
        fig_trend.update_layout(
            **_base_layout(height=240, t=10, b=50, l=50, r=20),
            xaxis=dict(
                showgrid=False, zeroline=False,
                tickfont=dict(size=10), tickangle=-30,
            ),
            yaxis=dict(
                showgrid=True, gridcolor=GRID, zeroline=False,
                tickfont=dict(size=10),
                title=dict(text="Rules", font=dict(size=11)),
            ),
        )
        st.plotly_chart(fig_trend, use_container_width=True, config={"displayModeBar": False})
    else:
        st.plotly_chart(_no_data_fig(180), use_container_width=True, config={"displayModeBar": False})

    # ── ③ Distribution — two-column layout ──────────────────────────────────
    _section("Composition & Breakdown")

    col_left, col_right = st.columns(2)

    # Left: Sprint vs Hot Fix  +  Release Status
    with col_left:
        st.markdown(
            '<p style="font-size:0.82rem;font-weight:600;color:#374151;margin-bottom:0.3rem;">Release Type</p>',
            unsafe_allow_html=True,
        )
        if btyp:
            type_map   = {d.get("type", "unknown"): d.get("count", 0) for d in btyp}
            type_labels = list(type_map.keys())
            type_vals   = list(type_map.values())
            type_colors = [
                C_INDIGO if t == "sprint" else C_TEAL if t == "hot_fix" else C_SLATE
                for t in type_labels
            ]
            pretty_labels = [t.replace("_", " ").title() for t in type_labels]
            fig_type = go.Figure(go.Bar(
                x=type_vals, y=pretty_labels,
                orientation="h",
                marker_color=type_colors,
                text=type_vals, textposition="auto",
                textfont=dict(size=13, color="#FFFFFF", family="Inter"),
                hovertemplate="<b>%{y}</b>: %{x} releases<extra></extra>",
            ))
            fig_type.update_layout(
                **_base_layout(height=160, t=6, b=10, l=10, r=20),
                xaxis=dict(showgrid=False, zeroline=False, visible=False),
                yaxis=dict(showgrid=False, zeroline=False, tickfont=dict(size=12)),
            )
            st.plotly_chart(fig_type, use_container_width=True, config={"displayModeBar": False})
        else:
            st.plotly_chart(_no_data_fig(120), use_container_width=True, config={"displayModeBar": False})

        st.markdown(
            '<p style="font-size:0.82rem;font-weight:600;color:#374151;margin-top:0.6rem;margin-bottom:0.3rem;">Release Status</p>',
            unsafe_allow_html=True,
        )
        if bsta:
            sta_sorted = sorted(bsta, key=lambda d: d.get("count", 0), reverse=True)
            sta_labels = [d.get("status", "").replace("_", " ").title() for d in sta_sorted]
            sta_vals   = [d.get("count", 0) for d in sta_sorted]
            sta_colors = []
            for d in sta_sorted:
                s = d.get("status", "")
                if s == "published":
                    sta_colors.append(C_TEAL)
                elif "pending" in s:
                    sta_colors.append(C_AMBER)
                elif "draft" in s:
                    sta_colors.append(C_SLATE)
                else:
                    sta_colors.append(C_INDIGO)
            fig_sta = go.Figure(go.Bar(
                x=sta_vals, y=sta_labels,
                orientation="h",
                marker_color=sta_colors,
                text=sta_vals, textposition="auto",
                textfont=dict(size=13, color="#FFFFFF", family="Inter"),
                hovertemplate="<b>%{y}</b>: %{x}<extra></extra>",
            ))
            fig_sta.update_layout(
                **_base_layout(height=160, t=6, b=10, l=10, r=20),
                xaxis=dict(showgrid=False, zeroline=False, visible=False),
                yaxis=dict(showgrid=False, zeroline=False, tickfont=dict(size=12)),
            )
            st.plotly_chart(fig_sta, use_container_width=True, config={"displayModeBar": False})
        else:
            st.plotly_chart(_no_data_fig(120), use_container_width=True, config={"displayModeBar": False})

    # Right: Engine Activity  +  Rule Format
    with col_right:
        st.markdown(
            '<p style="font-size:0.82rem;font-weight:600;color:#374151;margin-bottom:0.3rem;">Engine Activity <span style="font-weight:400;color:#9CA3AF;font-size:0.74rem;">(last 91 days)</span></p>',
            unsafe_allow_html=True,
        )
        if eng:
            eng_sorted  = sorted(eng, key=lambda d: d.get("count", 0), reverse=True)
            eng_labels  = [d.get("engine", "Unknown") for d in eng_sorted]
            eng_vals    = [d.get("count",  0)         for d in eng_sorted]
            # Gradient: most active = deep purple, others = lighter shades
            n = len(eng_labels)
            eng_colors  = SEQ[:n]
            fig_eng = go.Figure(go.Bar(
                x=eng_vals, y=eng_labels,
                orientation="h",
                marker_color=eng_colors,
                text=eng_vals, textposition="auto",
                textfont=dict(size=13, color="#FFFFFF", family="Inter"),
                hovertemplate="<b>%{y}</b>: %{x} releases<extra></extra>",
            ))
            fig_eng.update_layout(
                **_base_layout(height=max(160, 50 + 40 * n), t=6, b=10, l=10, r=20),
                xaxis=dict(showgrid=False, zeroline=False, visible=False),
                yaxis=dict(showgrid=False, zeroline=False, tickfont=dict(size=12)),
            )
            st.plotly_chart(fig_eng, use_container_width=True, config={"displayModeBar": False})
        else:
            st.plotly_chart(_no_data_fig(120), use_container_width=True, config={"displayModeBar": False})

        st.markdown(
            '<p style="font-size:0.82rem;font-weight:600;color:#374151;margin-top:0.6rem;margin-bottom:0.3rem;">Rule Format</p>',
            unsafe_allow_html=True,
        )
        if bfmt:
            fmt_sorted = sorted(bfmt, key=lambda d: d.get("count", 0), reverse=True)
            fmt_labels = [d.get("format", "Unknown").upper() for d in fmt_sorted]
            fmt_vals   = [d.get("count",  0)                 for d in fmt_sorted]
            fig_fmt = go.Figure(go.Bar(
                x=fmt_labels, y=fmt_vals,
                marker_color=SEQ[:len(fmt_labels)],
                text=fmt_vals, textposition="outside",
                textfont=dict(size=12, color=FONT),
                hovertemplate="<b>%{x}</b>: %{y} rules<extra></extra>",
            ))
            fig_fmt.update_layout(
                **_base_layout(height=160, t=6, b=30, l=10, r=10),
                xaxis=dict(showgrid=False, zeroline=False, tickfont=dict(size=11)),
                yaxis=dict(showgrid=True, gridcolor=GRID, zeroline=False, tickfont=dict(size=10)),
            )
            st.plotly_chart(fig_fmt, use_container_width=True, config={"displayModeBar": False})
        else:
            st.plotly_chart(_no_data_fig(120), use_container_width=True, config={"displayModeBar": False})

    # ── ④ Operational Insights — Top Contributors ────────────────────────────
    _section("Contributors", f"release activity · last {months} months")

    if cont:
        # Sort by release count descending
        cont_sorted = sorted(cont, key=lambda d: d.get("count", 0), reverse=True)
        rows_html = ""
        for rank, row in enumerate(cont_sorted, start=1):
            name      = row.get("created_by", "—")
            releases  = row.get("count", 0)
            last_act  = fmt_date(row["last_activity"]) if row.get("last_activity") else "—"
            medal     = {1: "🥇", 2: "🥈", 3: "🥉"}.get(rank, f"#{rank}")
            bar_pct   = min(100, int(releases / max(d.get("count",1) for d in cont_sorted) * 100))
            bar_html  = (
                f'<div style="display:flex;align-items:center;gap:8px;">'
                f'<span style="color:#6366F1;font-weight:700;font-size:1rem;">{releases}</span>'
                f'<div style="flex:1;background:#F3F4F6;border-radius:4px;height:6px;">'
                f'<div style="width:{bar_pct}%;background:linear-gradient(90deg,#6366F1,#7C3AED);height:6px;border-radius:4px;"></div>'
                f'</div></div>'
            )
            rows_html += (
                f'<tr>'
                f'<td style="padding:10px 16px;border-bottom:1px solid #F3F4F6;color:#6B7280;font-size:0.9rem;width:40px;">{medal}</td>'
                f'<td style="padding:10px 16px;border-bottom:1px solid #F3F4F6;color:#1F2937;font-weight:500;">{name}</td>'
                f'<td style="padding:10px 16px;border-bottom:1px solid #F3F4F6;min-width:180px;">{bar_html}</td>'
                f'<td style="padding:10px 16px;border-bottom:1px solid #F3F4F6;color:#6B7280;text-align:center;font-size:0.85rem;">{last_act}</td>'
                f'</tr>'
            )
        st.markdown(
            f'<table style="width:100%;border-collapse:collapse;background:#FFFFFF;'
            f'border:1px solid #E5E7EB;border-radius:10px;overflow:hidden;">'
            f'<thead><tr style="background:linear-gradient(135deg,#6366F1,#8B5CF6);">'
            f'<th style="padding:11px 16px;color:#FFFFFF;text-align:left;font-weight:600;font-size:0.8rem;letter-spacing:0.05em;width:40px;">#</th>'
            f'<th style="padding:11px 16px;color:#FFFFFF;text-align:left;font-weight:600;font-size:0.8rem;letter-spacing:0.05em;">Contributor</th>'
            f'<th style="padding:11px 16px;color:#FFFFFF;text-align:left;font-weight:600;font-size:0.8rem;letter-spacing:0.05em;">Releases</th>'
            f'<th style="padding:11px 16px;color:#FFFFFF;text-align:center;font-weight:600;font-size:0.8rem;letter-spacing:0.05em;">Last Activity</th>'
            f'</tr></thead>'
            f'<tbody>{rows_html}</tbody>'
            f'</table>',
            unsafe_allow_html=True,
        )
    else:
        st.info("No contributor data for this period.")


# ---------------------------------------------------------------------------
# Syntax Validation Page
# ---------------------------------------------------------------------------

YARA_EXAMPLE = '''rule GhostHacker_Ransomware
{
  meta:
    id             = "9d3ab811-0036-4226-a243-057d640a4f0e"
    author         = "Itamar_H"
    creation_date  = "2025-06-03"
    score          = 75
    stability      = "Verified"
    description    = "Ghosthacker - File encryption malware"
    classification = "RANSOMWARE"
    tags           = "Ransomware, CryptoMalware, FileEncryptor"
    mitre          = "T1486, T1059, T1082, T1490, T1005"
  strings:
    $a = "All Your Files Are Encrypted" nocase wide
    $b = "GhostHacker_ReadMe.txt" nocase
    $c = ".GhostHacker" wide
  condition:
    2 of them
}'''

SIGMA_EXAMPLE = '''title: Execution of Blindsight LSASS Dump Tool
id: d290f1ee-6c54-4b01-90e6-d701748f0851
author: Chen Aviani
description: Detects execution of the Blindsight tool used to dump LSASS memory
date: 15/03/2026
tags:
    - attack.ta0006
    - attack.t1003.001
actions:
  - mode: "report"
  - mode: "prevent"
logsource:
  category: process_creation
  product: windows
detection:
    selectionProcessName:
      - Image|contains: '\\blindsight.exe'
      - ImageBaseName: "blindsight.exe"
    selectionCommandLine:
      CommandLine|contains:
        - 'blindsight'
    condition: selectionProcessName or selectionCommandLine
level: high'''


def validation_page():
    page_header("Syntax Validation", "// paste a YARA or Sigma rule — auto-detect and validate")

    col_input, col_result = st.columns([1, 1], gap="large")

    with col_input:
        st.markdown("#### Rule Input")
        rule_text = st.text_area(
            "Paste YARA or Sigma rule",
            height=420,
            placeholder="Paste your YARA or Sigma rule here...",
            key="val_rule_text",
            label_visibility="collapsed",
        )
        btn_col, ex1_col, ex2_col = st.columns([1, 1, 1])
        with btn_col:
            validate_clicked = st.button("Validate", type="primary", use_container_width=True)
        with ex1_col:
            if st.button("Load YARA Example", use_container_width=True):
                st.session_state["val_rule_text"] = YARA_EXAMPLE
                st.rerun()
        with ex2_col:
            if st.button("Load Sigma Example", use_container_width=True):
                st.session_state["val_rule_text"] = SIGMA_EXAMPLE
                st.rerun()

    with col_result:
        st.markdown("#### Validation Result")
        if validate_clicked and rule_text.strip():
            with st.spinner("Validating..."):
                try:
                    r = api_post_json("/api/validation/validate", {"content": rule_text})
                    result = r.json()
                except Exception as e:
                    st.error(f"Validation request failed: {e}")
                    return

            fmt = result.get("format", "unknown").upper()
            valid = result.get("valid", False)
            errors = result.get("errors", [])
            warnings = result.get("warnings", [])

            # Format badge
            fmt_color = {"YARA": "#7C3AED", "SIGMA": "#6366F1", "UNKNOWN": "#DC2626"}.get(fmt, "#888")
            st.markdown(
                f'<div style="display:inline-flex;align-items:center;gap:0.5rem;margin-bottom:1rem;">'
                f'<span style="background:{fmt_color};color:#fff;font-size:0.7rem;font-weight:700;'
                f'padding:0.2rem 0.6rem;border-radius:3px;letter-spacing:0.08em;">{fmt}</span>'
                f'<span style="color:{"#16A34A" if valid and not errors else "#DC2626"};font-weight:600;">'
                f'{"✓ Valid" if valid and not errors else "✗ Invalid"}</span>'
                f'<span style="color:var(--text-muted);font-size:0.85rem;">'
                f'— {len(errors)} error(s), {len(warnings)} warning(s)</span>'
                f'</div>',
                unsafe_allow_html=True
            )

            if valid and not errors:
                st.success(f"Rule is valid.{f' ({len(warnings)} warning(s))' if warnings else ''}")

            if errors:
                st.markdown("**Errors**")
                for e in errors:
                    field = f"**{e.get('field')}:** " if e.get("field") else ""
                    line = f" *(line {e['line']})*" if e.get("line") else ""
                    st.markdown(
                        f'<div style="background:#FEF2F2;border-left:3px solid #DC2626;padding:0.5rem 0.75rem;'
                        f'margin-bottom:0.4rem;border-radius:0 4px 4px 0;font-size:0.85rem;display:flex;gap:0.5rem;align-items:flex-start;">'
                        + svg_icon("error", 15, "#DC2626", "margin-top:1px;flex-shrink:0;") +
                        f'<span>{field}{e.get("message","")}{line}</span></div>',
                        unsafe_allow_html=True
                    )

            if warnings:
                st.markdown("**Warnings**")
                for w in warnings:
                    field = f"**{w.get('field')}:** " if w.get("field") else ""
                    line = f" *(line {w['line']})*" if w.get("line") else ""
                    st.markdown(
                        f'<div style="background:#FFFBEB;border-left:3px solid #D97706;padding:0.5rem 0.75rem;'
                        f'margin-bottom:0.4rem;border-radius:0 4px 4px 0;font-size:0.85rem;display:flex;gap:0.5rem;align-items:flex-start;">'
                        + svg_icon("warning", 15, "#D97706", "margin-top:1px;flex-shrink:0;") +
                        f'<span>{field}{w.get("message","")}{line}</span></div>',
                        unsafe_allow_html=True
                    )

        elif validate_clicked:
            st.warning("Paste a rule first.")
        else:
            st.markdown(
                '<div style="background:var(--bg-elevated);border:1px dashed var(--border-default);'
                'border-radius:8px;padding:3rem;text-align:center;color:var(--text-muted);">'
                'Paste a rule on the left and click Validate</div>',
                unsafe_allow_html=True
            )


# ---------------------------------------------------------------------------
# VirusTotal Retrohunt Page
# ---------------------------------------------------------------------------

def virustotal_page():
    page_header("VT Retrohunt", "// VirusTotal retrohunt — submit, track, filter matches")

    # API Key section
    st.markdown("#### VirusTotal API Key")
    api_key_col, save_col, clear_col = st.columns([4, 1, 1])
    with api_key_col:
        vt_key = st.text_input(
            "VT API Key",
            type="password",
            value=st.session_state.get("vt_api_key", ""),
            placeholder="Enter your VirusTotal API key (v3)...",
            label_visibility="collapsed",
            key="vt_key_input",
        )
    with save_col:
        if st.button("Save Key", use_container_width=True):
            st.session_state["vt_api_key"] = vt_key.strip()
            st.success("Saved!")
    with clear_col:
        if st.button("Clear", use_container_width=True):
            st.session_state["vt_api_key"] = ""
            st.rerun()

    stored_key = st.session_state.get("vt_api_key", "").strip()
    if stored_key:
        st.markdown(
            f'<div style="font-size:0.8rem;color:#16A34A;margin-bottom:0.5rem;">'
            f'✓ Key set — stored in session only, sent as request header</div>',
            unsafe_allow_html=True
        )
    else:
        st.markdown(
            '<div style="font-size:0.8rem;color:var(--text-muted);margin-bottom:0.5rem;">'
            'No key set — running in demo mode with sample data</div>',
            unsafe_allow_html=True
        )

    st.markdown("---")

    def vt_headers():
        h = get_headers().copy()
        if stored_key:
            h["X-VT-Api-Key"] = stored_key
        return h

    tab_submit, tab_jobs = st.tabs(["Submit Retrohunt", "My Jobs"])

    # ── Submit tab ──
    with tab_submit:
        st.markdown("#### YARA Rule")
        yara_rule = st.text_area(
            "YARA rule for retrohunt",
            height=260,
            placeholder='rule MyRule {\n  strings:\n    $a = "suspicious"\n  condition: $a\n}',
            label_visibility="collapsed",
            key="vt_yara_input",
        )
        btn_main_col, btn_good_col = st.columns(2)
        with btn_main_col:
            submit_main = st.button(
                "Submit to Main corpus",
                type="primary",
                use_container_width=True,
                key="vt_submit_main",
                help="Run retrohunt against the full VirusTotal corpus (malware + goodware)",
            )
        with btn_good_col:
            submit_good = st.button(
                "Submit to Goodware corpus",
                use_container_width=True,
                key="vt_submit_good",
                help="Run retrohunt only against the goodware/clean-file corpus",
            )

        _corpus_to_submit = None
        if submit_main:
            _corpus_to_submit = "main"
        elif submit_good:
            _corpus_to_submit = "goodware"

        if _corpus_to_submit:
            if not yara_rule.strip():
                st.warning("Paste a YARA rule first.")
            else:
                with st.spinner(f"Submitting retrohunt to **{_corpus_to_submit}** corpus…"):
                    try:
                        r = requests.post(
                            f"{API}/api/virustotal/retrohunt",
                            json={"content": yara_rule, "corpus": _corpus_to_submit},
                            headers=vt_headers(),
                        )
                        data = r.json()
                    except Exception as e:
                        st.error(f"Request failed: {e}")
                        data = {}

                if data.get("configured") is False:
                    st.info("Running in demo mode — set your VT API key above for real submissions.")
                if data.get("job"):
                    job = data["job"]
                    st.success(
                        f"✓ Job submitted to **{_corpus_to_submit}** — "
                        f"ID: `{job.get('id')}` — Status: **{job.get('status')}**"
                    )
                    # Bust the jobs cache so the new job appears immediately in My Jobs
                    _ck = f"vt_live_jobs_{stored_key[:8] if stored_key else 'demo'}"
                    _sk = f"vt_stale_jobs_{stored_key[:8] if stored_key else 'demo'}"
                    st.session_state.pop(_ck, None)
                    st.session_state.pop(_sk, None)
                elif data.get("error"):
                    st.error(f"VT error: {data['error']}")

    # ── Jobs tab ──
    with tab_jobs:
        import time as _time

        # ── Auto-refresh control ──────────────────────────────────────────
        ctrl_col, refresh_col, clear_col = st.columns([3, 2, 2])
        with ctrl_col:
            auto_refresh = st.toggle("Live polling", value=True, key="vt_auto_refresh",
                                     help="Auto-refresh every 8 seconds while a job is running")
        with refresh_col:
            refresh_manual = st.button("Refresh now", key="vt_refresh", use_container_width=True, type="secondary")
        with clear_col:
            clear_jobs = st.button(
                "Clear list",
                key="vt_clear_jobs",
                use_container_width=True,
                type="secondary",
            )
        if clear_jobs:
            # Wipe cached live-jobs so the next render re-fetches from VT
            for k in list(st.session_state.keys()):
                if k.startswith("vt_live_jobs_") or k.startswith("vt_stale_jobs_"):
                    del st.session_state[k]
            st.session_state.pop("vt_next_poll", None)
            st.session_state.pop("vt_job_select", None)
            # No st.rerun() — cache miss drives a fresh fetch this render pass

        # ── Load job list (stale index — VT list endpoint is notoriously cached) ─
        # We cache stale_jobs in session_state too so that a newly submitted job
        # (which we inject immediately) survives across reruns until VT's list
        # endpoint catches up.
        _stale_cache_key = f"vt_stale_jobs_{stored_key[:8] if stored_key else 'demo'}"
        if refresh_manual or _stale_cache_key not in st.session_state:
            try:
                jobs_resp = requests.get(
                    f"{API}/api/virustotal/retrohunt",
                    headers=vt_headers(),
                    timeout=10,
                )
                jobs_data = jobs_resp.json()
            except Exception as e:
                st.error(f"Failed to load jobs: {e}")
                return

            if jobs_data.get("error"):
                st.error(f"VirusTotal error: {jobs_data['error']}")
                return

            st.session_state[_stale_cache_key] = jobs_data
        else:
            jobs_data = st.session_state[_stale_cache_key]

        is_demo = not jobs_data.get("configured", True)
        if is_demo:
            st.info("Demo mode — showing sample jobs. Enter your VT API key above for real jobs.")

        stale_jobs = jobs_data.get("jobs", [])
        if not stale_jobs:
            st.info("No jobs yet. Submit a YARA rule in the Submit tab first.")
            return

        # ── Refresh every job individually (VT list is notoriously stale) ───
        # Cache live statuses in session_state; refresh on manual button or
        # when auto-poll fires. Key is stored_key so it invalidates on key change.
        _cache_key = f"vt_live_jobs_{stored_key[:8] if stored_key else 'demo'}"
        from concurrent.futures import ThreadPoolExecutor
        import warnings as _warnings

        if refresh_manual or _cache_key not in st.session_state:
            st.session_state.pop(_cache_key, None)

            _hdrs = vt_headers()  # capture before entering threads

            def _fetch_job(j):
                try:
                    resp = requests.get(
                        f"{API}/api/virustotal/retrohunt/{j['id']}",
                        headers=_hdrs,
                        timeout=10,
                    )
                    fresh = resp.json().get("job")
                    if fresh:
                        return fresh
                except Exception:
                    pass
                return j

            # Suppress the ScriptRunContext warning that threads emit in Streamlit
            with _warnings.catch_warnings():
                _warnings.simplefilter("ignore")
                with ThreadPoolExecutor(max_workers=5) as pool:
                    live_jobs = list(pool.map(_fetch_job, stale_jobs))

            st.session_state[_cache_key] = live_jobs
        else:
            live_jobs = st.session_state[_cache_key]

        # ── Corpus filter ─────────────────────────────────────────────────
        _corpus_labels = {"main": "Main", "goodware": "Goodware", "": "All"}
        _all_corpora = sorted({j.get("corpus", "") for j in live_jobs if j.get("corpus")})
        _corpus_filter_opts = ["All"] + [c.capitalize() for c in _all_corpora]
        filter_col, sel_col = st.columns([2, 5])
        with filter_col:
            _corpus_filter = st.selectbox(
                "Filter by corpus",
                _corpus_filter_opts,
                key="vt_corpus_filter",
                label_visibility="collapsed",
            )
        filtered_jobs = live_jobs if _corpus_filter == "All" else [
            j for j in live_jobs if j.get("corpus", "").lower() == _corpus_filter.lower()
        ]

        # Build selector from LIVE statuses — include corpus in label
        def _job_label(j):
            corpus_tag = f"[{j.get('corpus','?').upper()}]"
            status_tag = j.get('status', '?')
            pct = f" {j.get('progress', 0):.0f}%" if j.get("status") in ("running", "starting") and j.get("progress") else ""
            matches = j.get("num_matches", 0)
            return f"{corpus_tag} {j.get('id','')} — {status_tag}{pct} — {matches} matches"

        with sel_col:
            job_options = {_job_label(j): j for j in filtered_jobs}
            if not job_options:
                st.info("No jobs match the selected corpus filter.")
                return
            selected_label = st.selectbox("Select job", list(job_options.keys()), key="vt_job_select")

        selected_job = job_options[selected_label]
        job_id = selected_job.get("id", "")

        # selected_job is already the live-fetched version; use it directly.
        fresh_job = selected_job

        live_matches = fresh_job.get("num_matches", 0)
        live_status  = fresh_job.get("status", "unknown")
        live_pct     = fresh_job.get("progress")  # float 0-100 or None
        live_corpus  = fresh_job.get("corpus", "—")

        # ── Status banner ─────────────────────────────────────────────────
        _STATUS_COLOR = {
            "finished": "#16A34A",
            "running":  "#D97706",
            "queued":   "#6366F1",
            "starting": "#6366F1",
            "failed":   "#DC2626",
        }
        _STATUS_BG = {
            "finished": "#F0FDF4",
            "running":  "#FFFBEB",
            "queued":   "#EEF2FF",
            "starting": "#EEF2FF",
            "failed":   "#FEF2F2",
        }
        _CORPUS_COLOR = {"main": "#6366F1", "goodware": "#0891B2", "": "#9CA3AF"}
        status_color  = _STATUS_COLOR.get(live_status, "#888")
        status_bg     = _STATUS_BG.get(live_status, "#F9FAFB")
        corpus_color  = _CORPUS_COLOR.get(live_corpus.lower(), "#6B7280")

        pct_text = f" — {live_pct:.1f}% scanned" if live_pct is not None and live_status in ("running", "starting") else ""
        st.markdown(
            f'<div style="background:{status_bg};border:1px solid {status_color}33;'
            f'border-radius:8px;padding:0.75rem 1rem;margin-bottom:1rem;'
            f'display:flex;align-items:center;gap:0.75rem;flex-wrap:wrap;">'
            f'<span style="width:10px;height:10px;border-radius:50%;background:{status_color};'
            f'{"animation:pulse 1.2s infinite;" if live_status in ("running","starting","queued") else ""}flex-shrink:0;"></span>'
            f'<span style="font-weight:700;color:{status_color};font-size:1rem;">{live_status.upper()}</span>'
            f'<span style="background:{corpus_color}22;color:{corpus_color};border:1px solid {corpus_color}44;'
            f'border-radius:4px;padding:1px 8px;font-size:0.78rem;font-weight:600;letter-spacing:0.03em;">'
            f'{live_corpus.upper()}</span>'
            f'<span style="color:#6B7280;font-size:0.88rem;">{pct_text}</span>'
            f'<span style="margin-left:auto;font-size:0.82rem;color:#374151;">'
            f'<b>{live_matches}</b> match{"es" if live_matches != 1 else ""} so far</span>'
            f'</div>',
            unsafe_allow_html=True,
        )

        # Progress bar (only when we have a real percentage)
        if live_status in ("running", "starting") and live_pct is not None:
            st.progress(min(float(live_pct) / 100.0, 1.0))
        elif live_status in ("running", "starting", "queued"):
            st.progress(0.0, text="Scanning in progress…")

        # Metric row
        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric("Total Matches", live_matches)
        with c2:
            st.metric("Corpus", live_corpus.capitalize())
        with c3:
            cd = fresh_job.get("creation_date") or selected_job.get("creation_date")
            date_str = datetime.fromtimestamp(cd).strftime("%Y-%m-%d %H:%M") if cd else "—"
            st.metric("Submitted", date_str)

        # ── Tag filter ───────────────────────────────────────────────────
        st.markdown("#### Filter by Tag")
        tag_options = ["PS", "Executable", "Document", "Script", "Archive", "DLL", "Trojan", "PE", "PDF", "Office", "ELF", "macOS"]
        selected_tags = st.multiselect(
            "Tags",
            tag_options,
            label_visibility="collapsed",
            key="vt_tag_filter",
        )
        tags_param = ",".join(selected_tags) if selected_tags else None

        # ── Matches ──────────────────────────────────────────────────────
        try:
            url = f"{API}/api/virustotal/retrohunt/{job_id}/matches"
            params = {"tags": tags_param} if tags_param else {}
            matches_data = requests.get(url, headers=vt_headers(), params=params, timeout=10).json()
        except Exception as e:
            st.error(f"Failed to load matches: {e}")
            matches_data = {}

        matches = matches_data.get("matches", [])
        st.markdown(f"#### Matches ({len(matches)})")

        if live_status in ("running", "starting", "queued") and not matches:
            st.info("Job is still running — matches will appear here as they are found. Page polls automatically every 8 seconds.")
        elif not matches:
            st.info("No matches found for selected filters." if selected_tags else "No matches for this job.")
        else:
            import pandas as pd
            rows = []
            for m in matches:
                sha = m.get("sha256", "")
                rows.append({
                    "File Name":  m.get("file_name", "unknown"),
                    "SHA256":     sha[:16] + "…" if len(sha) > 16 else sha,
                    "Full SHA256": sha,
                    "Tags":       ", ".join((m.get("tags") or [])[:4]),
                    "Detection":  m.get("detection_ratio", "—"),
                    "First Seen": fmt_date(m["first_submission_date"]) if m.get("first_submission_date") else "—",
                })
            df = pd.DataFrame(rows)
            st.dataframe(
                df[["File Name", "SHA256", "Tags", "Detection", "First Seen"]],
                use_container_width=True,
                hide_index=True,
            )
            with st.expander("Full SHA256 values"):
                for m in matches:
                    st.code(m.get("sha256", ""), language=None)

        # ── Auto-refresh for active jobs ──────────────────────────────────
        # Clear the live-jobs cache before rerunning so all jobs are re-fetched
        # from the individual per-job endpoint (VT list is stale/cached).
        _POLL_INTERVAL = 8  # seconds
        if live_status in ("running", "starting", "queued") and auto_refresh:
            _now = _time.time()
            _due = st.session_state.get("vt_next_poll", 0)
            if _now >= _due:
                st.session_state["vt_next_poll"] = _now + _POLL_INTERVAL
                # Bust live-jobs cache (stale list cache keeps its TTL to avoid hammering VT)
                st.session_state.pop(_cache_key, None)
                _time.sleep(0.3)
                st.rerun()
            else:
                # Show a countdown indicator
                _remaining = max(0, int(_due - _now))
                st.caption(f"Next auto-refresh in ~{_remaining}s")


# ---------------------------------------------------------------------------
# Confluence Knowledge Base Page
# ---------------------------------------------------------------------------

def confluence_page():
    page_header("Knowledge Base", "// Confluence docs — procedures, training, sensor guides")

    CATEGORIES = [
        {"id": "release",  "label": "Release Procedures", "icon": "release"},
        {"id": "jira",     "label": "Jira Guides",        "icon": "jira"},
        {"id": "fp",       "label": "FP Management",      "icon": "fp"},
        {"id": "training", "label": "Training Materials",  "icon": "training"},
        {"id": "sensor",   "label": "Sensor Docs",         "icon": "sensor"},
        {"id": "infra",    "label": "Backend / Infra",     "icon": "infra"},
    ]

    # Check if configured
    try:
        pages_resp = api_get("/api/confluence/pages").json()
        is_configured = pages_resp.get("configured", False)
    except Exception:
        is_configured = False
        pages_resp = {"configured": False, "categories": [], "pages": []}

    # ── Atlassian credentials panel ──────────────────────────────────────────
    role = st.session_state.get("role", "")
    can_configure = role in ("admin", "manager", "release_manager", "researcher")

    with st.expander(
        "  Atlassian / Confluence Connection" + (" — Connected" if is_configured else " — Not connected"),
        expanded=not is_configured,
    ):
        if not can_configure:
            st.info("Contact an admin to configure the Confluence connection.")
        else:
            st.markdown(
                '<div style="font-size:0.82rem;color:var(--text-muted);margin-bottom:0.8rem;">'
                'Credentials are saved to the backend <code>.env</code> file and take effect immediately '
                '— no restart required.</div>',
                unsafe_allow_html=True
            )
            c1, c2, c3 = st.columns(3)
            with c1:
                conf_url = st.text_input(
                    "Confluence Base URL",
                    placeholder="https://yourorg.atlassian.net",
                    value=st.session_state.get("conf_cred_url", ""),
                    key="conf_cred_url_input",
                )
            with c2:
                conf_email = st.text_input(
                    "User Email",
                    placeholder="you@company.com",
                    value=st.session_state.get("conf_cred_email", ""),
                    key="conf_cred_email_input",
                )
            with c3:
                conf_token = st.text_input(
                    "API Token",
                    type="password",
                    placeholder="Atlassian API token…",
                    value=st.session_state.get("conf_cred_token", ""),
                    key="conf_cred_token_input",
                )
            st.markdown(
                '<div style="font-size:0.75rem;color:var(--text-muted);margin-top:0.3rem;">'
                'Generate your API token at '
                '<a href="https://id.atlassian.com/manage-profile/security/api-tokens" '
                'target="_blank" style="color:var(--purple-accent);">id.atlassian.com → Security → API tokens</a>'
                '</div>',
                unsafe_allow_html=True
            )
            save_col, _ = st.columns([2, 8])
            with save_col:
                if st.button("Save Credentials", type="primary", use_container_width=True, key="conf_save_creds"):
                    if not any([conf_url.strip(), conf_email.strip(), conf_token.strip()]):
                        st.warning("Fill in at least one field to save.")
                    else:
                        try:
                            resp = api_post_json("/api/confluence/credentials", {
                                "base_url": conf_url.strip(),
                                "api_token": conf_token.strip(),
                                "user_email": conf_email.strip(),
                            })
                            result = resp.json()
                            if result.get("saved"):
                                st.success("Credentials saved to .env — Confluence is now connected.")
                                st.session_state["conf_cred_url"] = conf_url.strip()
                                st.session_state["conf_cred_email"] = conf_email.strip()
                                st.session_state["conf_cred_token"] = conf_token.strip()
                                st.rerun()
                            else:
                                detail = result.get("detail", str(result))
                                st.error(f"Save failed: {detail}")
                        except Exception as e:
                            st.error(f"Error saving credentials: {e}")

    if not is_configured:
        st.markdown(
            '<div style="background:#FFFBEB;border:1px solid #FDE68A;border-radius:8px;'
            'padding:1rem 1.2rem;margin-bottom:1.2rem;font-size:0.9rem;display:flex;gap:0.6rem;align-items:flex-start;">'
            + svg_icon("warning", 16, "#D97706", "margin-top:2px;flex-shrink:0;") +
            '<span>You can still browse the category structure below, but search and page loading '
            'require an active Confluence connection.</span></div>',
            unsafe_allow_html=True
        )

    # Search bar
    search_col, btn_col = st.columns([5, 1])
    with search_col:
        query = st.text_input("Search Confluence", placeholder="Type to search docs, procedures, guides...",
                              label_visibility="collapsed", key="conf_query")
    with btn_col:
        search_clicked = st.button("Search", use_container_width=True, type="primary")

    # Category buttons
    st.markdown("#### Browse by Category")
    cat_cols = st.columns(len(CATEGORIES))
    selected_cat = st.session_state.get("conf_cat")
    for i, cat in enumerate(CATEGORIES):
        with cat_cols[i]:
            active = selected_cat == cat["id"]
            btn_style = "primary" if active else "secondary"
            if st.button(cat["label"], key=f"cat_{cat['id']}",
                         use_container_width=True, type=btn_style):
                st.session_state["conf_cat"] = cat["id"] if not active else None
                st.rerun()

    st.markdown("---")

    # When user clicks Search: fetch and cache results
    if search_clicked and query.strip():
        st.session_state["conf_search_query"] = query.strip()
        st.session_state.pop("conf_search_results", None)
        st.session_state.pop("conf_search_api_error", None)
        with st.spinner("Searching Confluence..."):
            try:
                results = api_get(f"/api/confluence/search?q={query}").json()
                st.session_state["conf_search_results"] = results.get("results", [])
                st.session_state["conf_search_api_error"] = results.get("error")
            except Exception as e:
                st.error(f"Search request failed: {e}")
                st.session_state["conf_search_results"] = []
                st.session_state["conf_search_api_error"] = None

    # Show results if we have them (from this click OR from a previous click that was preserved)
    _cached_results = st.session_state.get("conf_search_results")
    _cached_query = st.session_state.get("conf_search_query", "")
    if _cached_results is not None and _cached_query:
        items = _cached_results
        api_error = st.session_state.get("conf_search_api_error")

        if api_error:
            st.error(f"Confluence error: {api_error}")
        elif not items:
            st.info("No results found. Try a different search term or check that the page exists in your Confluence space.")
        else:
            st.markdown(f"**{len(items)} result(s)** for *{_cached_query}*")
            for item in items:
                label = f"{item.get('title', 'Untitled')} — {item.get('space', '')}"
                _page_id = item.get("id", "")
                _content_key = f"conf_content_{_page_id}"
                _error_key   = f"conf_error_{_page_id}"
                _has_content = bool(st.session_state.get(_content_key))
                with st.expander(label, expanded=_has_content):
                    snippet = item.get("snippet", "")
                    if snippet:
                        st.markdown(snippet)
                    col_btn, col_link = st.columns([2, 3])
                    with col_btn:
                        if _page_id:
                            if st.button("Load full content", key=f"load_{_page_id}"):
                                with st.spinner("Loading page content…"):
                                    try:
                                        pg = api_get(f"/api/confluence/page/{_page_id}").json()
                                        if pg.get("error"):
                                            st.session_state[_error_key] = pg["error"]
                                            st.session_state.pop(_content_key, None)
                                        else:
                                            st.session_state[_content_key] = pg.get("content") or "(Page has no text content)"
                                            st.session_state.pop(_error_key, None)
                                    except Exception as e:
                                        st.session_state[_error_key] = str(e)
                                        st.session_state.pop(_content_key, None)
                                st.rerun()
                    with col_link:
                        if item.get("url"):
                            st.markdown(f"[Open in Confluence ↗]({item['url']})")
                    if st.session_state.get(_error_key):
                        st.error(st.session_state[_error_key])
                    if st.session_state.get(_content_key):
                        _md_content = st.session_state[_content_key]
                        st.markdown("---")
                        st.markdown(_md_content, unsafe_allow_html=False)
                        with st.expander("View raw text"):
                            st.text_area("Raw", _md_content, height=200, key=f"ta_{_page_id}", label_visibility="collapsed")
        return

    # Category page list
    if selected_cat and is_configured:
        cat_info = next((c for c in CATEGORIES if c["id"] == selected_cat), None)
        if cat_info:
            st.markdown(f"#### {cat_info['label']}")
            with st.spinner("Loading pages..."):
                try:
                    results = api_get(f"/api/confluence/search?q={cat_info['label']}").json()
                    items = results.get("results", [])
                except Exception:
                    items = []

            if not items:
                st.info("No pages found for this category. Make sure your Confluence space has pages labelled correctly.")
            else:
                for item in items:
                    _page_id = item.get("id", "")
                    _content_key = f"conf_content_{_page_id}"
                    _error_key   = f"conf_error_{_page_id}"
                    _has_content = bool(st.session_state.get(_content_key))
                    with st.expander(f"{item.get('title', 'Untitled')}", expanded=_has_content):
                        if item.get("snippet"):
                            st.markdown(item["snippet"])
                        if _page_id and st.button("Load content", key=f"pg_{_page_id}"):
                            with st.spinner("Loading page content…"):
                                try:
                                    pg = api_get(f"/api/confluence/page/{_page_id}").json()
                                    if pg.get("error"):
                                        st.session_state[_error_key] = pg["error"]
                                        st.session_state.pop(_content_key, None)
                                    else:
                                        st.session_state[_content_key] = pg.get("content") or "(Page has no text content)"
                                        if pg.get("url"):
                                            st.session_state[f"conf_url_{_page_id}"] = pg["url"]
                                        st.session_state.pop(_error_key, None)
                                except Exception as e:
                                    st.session_state[_error_key] = str(e)
                                    st.session_state.pop(_content_key, None)
                            st.rerun()
                        if st.session_state.get(_error_key):
                            st.error(st.session_state[_error_key])
                        if st.session_state.get(_content_key):
                            _md_content = st.session_state[_content_key]
                            st.markdown("---")
                            st.markdown(_md_content, unsafe_allow_html=False)
                            with st.expander("View raw text"):
                                st.text_area("Raw", _md_content, height=200, key=f"ta2_{_page_id}", label_visibility="collapsed")
                            if st.session_state.get(f"conf_url_{_page_id}"):
                                st.markdown(f"[Open in Confluence ↗]({st.session_state[f'conf_url_{_page_id}']})")
    elif selected_cat and not is_configured:
        st.info("Connect Confluence to browse category pages.")
    else:
        # Show category grid as cards
        st.markdown("Select a category above to browse pages, or use the search bar.")
        card_css = ("background:var(--bg-surface);border:1px solid var(--border-default);"
                    "border-radius:10px;padding:1.4rem 1rem;text-align:center;cursor:pointer;"
                    "box-shadow:var(--shadow-card);transition:border-color 0.15s,box-shadow 0.15s;")
        cols = st.columns(3)
        for i, cat in enumerate(CATEGORIES):
            with cols[i % 3]:
                icon_html = svg_icon(cat["icon"], 32, "var(--purple-accent)")
                st.markdown(
                    f'<div style="{card_css}">'
                    f'<div style="display:flex;justify-content:center;margin-bottom:0.6rem;">{icon_html}</div>'
                    f'<div style="font-weight:600;font-size:0.9rem;color:var(--text-primary);">{cat["label"]}</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )


def admin_page():
    page_header("Admin", "// engine and repository configuration")

    if st.session_state.get("role") != "admin":
        st.error("Admin access required.")
        return

    tab_engines, tab_repos, tab_settings, tab_access = st.tabs(["Engines", "Repositories", "Settings", "Access Log"])

    with tab_engines:
        er = api_get("/api/admin/engines")
        if er.ok:
            engines = er.json()
            engine_count = len(engines)

            st.markdown(
                f'<div class="config-section">'
                f'<div class="config-section-header">'
                f'<div class="config-section-title">'
                f'<span style="color:var(--purple-accent);width:16px;height:16px;display:inline-flex;">{ICON_TERMINAL}</span>'
                f'Detection Engines</div>'
                f'<span class="config-section-count">{engine_count} configured</span>'
                f'</div>', unsafe_allow_html=True)

            if not engines:
                st.markdown(
                    '<div style="padding:24px 20px;text-align:center;color:var(--text-dim);font-size:0.78rem;">'
                    '<span style="font-family:JetBrains Mono,monospace;color:var(--purple-accent);opacity:0.4;">&#8226;</span>'
                    'no engines configured</div>', unsafe_allow_html=True)

            items_html = ""
            for eng in engines:
                fmts = eng.get("supported_formats", [])
                fmts_html = "".join(f'<span class="rule-fmt" style="margin-left:4px;">{f}</span>' for f in fmts) if fmts else '<span style="color:var(--text-dim);font-size:0.72rem;">no formats</span>'
                desc = eng.get("description", "")
                items_html += (
                    f'<div class="config-item">'
                    f'<div class="config-icon config-icon-engine">'
                    f'<span style="width:16px;height:16px;display:inline-flex;">{ICON_TERMINAL}</span>'
                    f'</div>'
                    f'<div style="flex:1;min-width:0;">'
                    f'<div class="config-name">{eng["name"]}</div>'
                    f'{"<div class=config-desc>" + desc + "</div>" if desc else ""}'
                    f'</div>'
                    f'<div class="config-tags">{fmts_html}</div>'
                    f'</div>'
                )

            st.markdown(items_html + '</div>', unsafe_allow_html=True)

        with st.expander("Add Engine"):
            with st.form("add_engine"):
                name = st.text_input("Name")
                desc = st.text_input("Description")
                if st.form_submit_button("Create", type="primary"):
                    resp = api_post_json("/api/admin/engines", {"name": name, "description": desc})
                    if resp and resp.ok:
                        st.rerun()

    with tab_repos:
        rr = api_get("/api/admin/repositories")
        if rr.ok:
            repos = rr.json()
            repo_count = len(repos)

            st.markdown(
                f'<div class="config-section">'
                f'<div class="config-section-header">'
                f'<div class="config-section-title">'
                f'<span style="color:var(--indigo-accent);width:16px;height:16px;display:inline-flex;">{ICON_GIT}</span>'
                f'Git Repositories</div>'
                f'<span class="config-section-count">{repo_count} configured</span>'
                f'</div>', unsafe_allow_html=True)

            if not repos:
                st.markdown(
                    '<div style="padding:24px 20px;text-align:center;color:var(--text-dim);font-size:0.78rem;">'
                    '<span style="font-family:JetBrains Mono,monospace;color:var(--purple-accent);opacity:0.4;">&#8226;</span>'
                    'no repositories configured</div>', unsafe_allow_html=True)

            items_html = ""
            for repo in repos:
                url = repo.get("url", "")
                url_display = url if len(url) < 50 else url[:47] + "..."
                items_html += (
                    f'<div class="config-item">'
                    f'<div class="config-icon config-icon-repo">'
                    f'<span style="width:16px;height:16px;display:inline-flex;">{ICON_GIT}</span>'
                    f'</div>'
                    f'<div style="flex:1;min-width:0;">'
                    f'<div class="config-name">{repo["name"]}</div>'
                    f'<div class="config-desc" style="font-family:JetBrains Mono,monospace;font-size:0.72rem;">{url_display}</div>'
                    f'</div>'
                    f'<span class="badge badge-published" style="font-size:0.58rem;">ACTIVE</span>'
                    f'</div>'
                )

            st.markdown(items_html + '</div>', unsafe_allow_html=True)

        with st.expander("Add Repository"):
            with st.form("add_repo"):
                name = st.text_input("Name", key="repo_name")
                url = st.text_input("URL", key="repo_url")
                if st.form_submit_button("Create", type="primary"):
                    resp = api_post_json("/api/admin/repositories", {"name": name, "url": url})
                    if resp and resp.ok:
                        st.rerun()

    with tab_settings:
        # Trust Boundary — the core product rule
        st.markdown(
            f'<div class="config-section">'
            f'<div class="config-section-header">'
            f'<div class="config-section-title">'
            f'<span style="color:var(--purple-accent);width:16px;height:16px;display:inline-flex;">{ICON_SHIELD}</span>'
            f'Trust Boundary</div>'
            f'<span class="badge badge-published" style="font-size:0.58rem;">ENFORCED</span>'
            f'</div>'
            f'<div class="config-item">'
            f'<div style="flex:1;">'
            f'<div class="config-name" style="font-size:0.82rem;">Git Operations</div>'
            f'<div class="config-desc">This system never executes <code style="font-family:JetBrains Mono,monospace;font-size:0.72rem;color:var(--purple-accent);">git commit</code> or <code style="font-family:JetBrains Mono,monospace;font-size:0.72rem;color:var(--purple-accent);">git push</code>. All git operations are human-owned and executed by the user in their own terminal.</div>'
            f'</div>'
            f'<span class="badge badge-published" style="font-size:0.58rem;">IMMUTABLE</span>'
            f'</div>'
            f'<div class="config-item">'
            f'<div style="flex:1;">'
            f'<div class="config-name" style="font-size:0.82rem;">Commit Hash Verification</div>'
            f'<div class="config-desc">User provides commit hash after manual git commit. Verified as 7-64 hex characters (format-only). No remote repo connection or branch verification.</div>'
            f'</div>'
            f'<span class="badge badge-pending" style="font-size:0.58rem;">FORMAT ONLY</span>'
            f'</div>'
            f'<div style="padding:10px 20px 14px;font-size:0.68rem;color:var(--text-dim);font-family:JetBrains Mono,monospace;line-height:1.6;">'
            f'// this boundary cannot be overridden by any user role or configuration change<br>'
            f'// prepare → user commits → user provides hash → system records → published</div>'
            f'</div>', unsafe_allow_html=True)

        # Commit Verification Configuration
        st.markdown(
            f'<div class="config-section">'
            f'<div class="config-section-header">'
            f'<div class="config-section-title">'
            f'<span style="color:var(--purple-accent);width:16px;height:16px;display:inline-flex;">{ICON_SHIELD}</span>'
            f'Commit Verification</div>'
            f'<span class="config-section-count">stub provider</span>'
            f'</div>'
            f'<div class="config-item">'
            f'<div style="flex:1;">'
            f'<div class="config-name" style="font-size:0.82rem;">Git Provider</div>'
            f'<div class="config-desc">Determines how commit hashes are verified against a remote repository. '
            f'Currently using <b style="color:var(--amber-accent);">StubGitProvider</b> — all hashes are accepted on format validation only.</div>'
            f'</div>'
            f'<span class="badge badge-draft" style="font-size:0.58rem;">STUB</span>'
            f'</div>'
            f'<div class="config-item">'
            f'<div style="flex:1;">'
            f'<div class="config-name" style="font-size:0.82rem;">Verification Methods</div>'
            f'<div class="config-desc">'
            f'<code style="font-family:JetBrains Mono,monospace;font-size:0.68rem;color:var(--green-accent);">format_only</code> hash passes regex · '
            f'<code style="font-family:JetBrains Mono,monospace;font-size:0.68rem;color:var(--green-accent);">provider_confirmed</code> remote verified · '
            f'<code style="font-family:JetBrains Mono,monospace;font-size:0.68rem;color:var(--amber-accent);">provider_unavailable</code> remote unreachable · '
            f'<code style="font-family:JetBrains Mono,monospace;font-size:0.68rem;color:var(--red-accent);">provider_mismatch</code> not found on remote'
            f'</div>'
            f'</div>'
            f'<span class="badge badge-pending" style="font-size:0.58rem;">4 METHODS</span>'
            f'</div>'
            f'<div class="config-item">'
            f'<div style="flex:1;">'
            f'<div class="config-name" style="font-size:0.82rem;">Verification Outcomes</div>'
            f'<div class="config-desc">'
            f'Accepted: format only, provider confirmed. '
            f'Rejected: provider mismatch, validation failed, invalid state. '
            f'Stored in <code style="font-family:JetBrains Mono,monospace;font-size:0.68rem;color:var(--purple-accent);">verification_details</code> JSON.</div>'
            f'</div>'
            f'<span class="badge badge-sprint" style="font-size:0.58rem;">5 OUTCOMES</span>'
            f'</div>'
            f'<div style="padding:10px 20px 14px;font-size:0.68rem;color:var(--text-dim);font-family:JetBrains Mono,monospace;line-height:1.6;">'
            f'// stub provider always returns provider_unavailable → accepted on format<br>'
            f'// to enable remote verification: implement GitHubAdapter or GitLabAdapter<br>'
            f'// and call set_provider() in backend startup</div>'
            f'</div>', unsafe_allow_html=True)

        # Release Workflow Configuration
        st.markdown(
            f'<div class="config-section">'
            f'<div class="config-section-header">'
            f'<div class="config-section-title">'
            f'<span style="color:var(--purple-accent);width:16px;height:16px;display:inline-flex;">{ICON_TERMINAL}</span>'
            f'Release Workflow</div>'
            f'</div>'
            f'<div class="config-item">'
            f'<div style="flex:1;">'
            f'<div class="config-name" style="font-size:0.82rem;">Release Lifecycle</div>'
            f'<div class="config-desc">draft → pending_publish (awaiting commit) → published. Failed state available for error handling.</div>'
            f'</div>'
            f'<span class="badge badge-published" style="font-size:0.58rem;">ACTIVE</span>'
            f'</div>'
            f'<div class="config-item">'
            f'<div style="flex:1;">'
            f'<div class="config-name" style="font-size:0.82rem;">Release Types</div>'
            f'<div class="config-desc">Sprint releases (standard) and Hot Fix releases (emergency). Version auto-incremented based on type.</div>'
            f'</div>'
            f'<span class="badge badge-sprint" style="font-size:0.58rem;">2 TYPES</span>'
            f'</div>'
            f'<div class="config-item">'
            f'<div style="flex:1;">'
            f'<div class="config-name" style="font-size:0.82rem;">Needs Attention Threshold</div>'
            f'<div class="config-desc">Pending releases older than 48 hours are flagged as "Needs Attention" on the dashboard.</div>'
            f'</div>'
            f'<span class="badge badge-pending" style="font-size:0.58rem;">48H</span>'
            f'</div>'
            f'<div class="config-item">'
            f'<div style="flex:1;">'
            f'<div class="config-name" style="font-size:0.82rem;">AI Summaries</div>'
            f'<div class="config-desc">Generated from deterministic release data (rule counts, formats, change types). Not an LLM source of truth.</div>'
            f'</div>'
            f'<span class="badge badge-sprint" style="font-size:0.58rem;">DETERMINISTIC</span>'
            f'</div>'
            f'</div>', unsafe_allow_html=True)

        # Jira Integration
        st.markdown(
            f'<div class="config-section">'
            f'<div class="config-section-header">'
            f'<div class="config-section-title">'
            f'<span style="color:var(--amber-accent);width:16px;height:16px;display:inline-flex;">{ICON_PACKAGE}</span>'
            f'Jira Integration</div>'
            f'<span class="config-section-count">stub mode</span>'
            f'</div>'
            f'<div class="config-item">'
            f'<div style="flex:1;">'
            f'<div class="config-name" style="font-size:0.82rem;">Epic Creation Trigger</div>'
            f'<div class="config-desc">Jira epics are created after user confirms commit hash (publish confirmation). Trigger: POST /releases/&lbrace;id&rbrace;/confirm.</div>'
            f'</div>'
            f'<span class="badge badge-draft" style="font-size:0.58rem;">STUB</span>'
            f'</div>'
            f'<div class="config-item">'
            f'<div style="flex:1;">'
            f'<div class="config-name" style="font-size:0.82rem;">Field Mapping</div>'
            f'<div class="config-desc">Version, release type, rule count, commit hash, and confirmed_by are mapped to Jira epic fields.</div>'
            f'</div>'
            f'<span class="badge badge-draft" style="font-size:0.58rem;">CONFIGURED</span>'
            f'</div>'
            f'<div class="config-item">'
            f'<div style="flex:1;">'
            f'<div class="config-name" style="font-size:0.82rem;">Project / Epic Key Prefix</div>'
            f'<div class="config-desc">Currently using stub prefix DET-. Configure your Jira project key when connecting a real Jira instance.</div>'
            f'</div>'
            f'<span class="badge badge-draft" style="font-size:0.58rem;">DET-*</span>'
            f'</div>'
            f'<div style="padding:10px 20px 14px;font-size:0.68rem;color:var(--text-dim);font-family:JetBrains Mono,monospace;line-height:1.6;">'
            f'// stub mode: epics are generated locally with mock keys<br>'
            f'// to connect: configure JIRA_URL, JIRA_PROJECT, and JIRA_API_TOKEN in backend env</div>'
            f'</div>', unsafe_allow_html=True)

        # Role Permissions
        st.markdown(
            f'<div class="config-section">'
            f'<div class="config-section-header">'
            f'<div class="config-section-title">'
            f'<span style="color:var(--indigo-accent);width:16px;height:16px;display:inline-flex;">{ICON_LOCK}</span>'
            f'Role Permissions</div>'
            f'</div>'
            f'<div class="config-item">'
            f'<div style="flex:1;">'
            f'<div class="config-name" style="font-size:0.82rem;">viewer</div>'
            f'<div class="config-desc">Read-only access to dashboard, history, and compare. Cannot prepare or confirm releases.</div>'
            f'</div>'
            f'<span class="badge badge-draft" style="font-size:0.58rem;">READ ONLY</span>'
            f'</div>'
            f'<div class="config-item">'
            f'<div style="flex:1;">'
            f'<div class="config-name" style="font-size:0.82rem;">researcher</div>'
            f'<div class="config-desc">Can upload rules, prepare releases, and confirm publish (provide commit hash).</div>'
            f'</div>'
            f'<span class="badge badge-pending" style="font-size:0.58rem;">PREPARE + CONFIRM</span>'
            f'</div>'
            f'<div class="config-item">'
            f'<div style="flex:1;">'
            f'<div class="config-name" style="font-size:0.82rem;">release_manager</div>'
            f'<div class="config-desc">Same as researcher. Intended for team leads managing release cycles.</div>'
            f'</div>'
            f'<span class="badge badge-pending" style="font-size:0.58rem;">PREPARE + CONFIRM</span>'
            f'</div>'
            f'<div class="config-item">'
            f'<div style="flex:1;">'
            f'<div class="config-name" style="font-size:0.82rem;">admin</div>'
            f'<div class="config-desc">Full access including engine/repository management and this settings page.</div>'
            f'</div>'
            f'<span class="badge badge-published" style="font-size:0.58rem;">FULL ACCESS</span>'
            f'</div>'
            f'</div>', unsafe_allow_html=True)

    with tab_access:
        st.markdown(
            '<div class="config-section">'
            '<div class="config-section-header">'
            '<div class="config-section-title">'
            f'<span style="color:var(--purple-accent);width:16px;height:16px;display:inline-flex;">{ICON_SHIELD}</span>'
            'User Access Log</div>'
            '<span style="font-size:0.68rem;color:var(--text-dim);font-family:JetBrains Mono,monospace;">real-time · local db</span>'
            '</div></div>',
            unsafe_allow_html=True,
        )

        # Fetch only login events from the audit log
        ar = api_get("/api/history/audit?limit=200")
        if not ar.ok:
            st.error("Could not load access log.")
        else:
            all_events = ar.json()
            login_events = [e for e in all_events if e.get("action") == "user_login"]

            if not login_events:
                st.markdown(
                    '<div style="padding:32px 20px;text-align:center;color:var(--text-dim);font-size:0.82rem;">'
                    'No login events yet — they appear here after first login.</div>',
                    unsafe_allow_html=True,
                )
            else:
                # Summary strip
                unique_users = len({e.get("actor") for e in login_events})
                unique_ips   = len({e.get("details", {}).get("ip", "") for e in login_events if e.get("details", {}).get("ip")})
                last_login   = login_events[0]["created_at"][:16].replace("T", " ") if login_events else "—"

                s1, s2, s3 = st.columns(3)
                for col, val, lbl, clr in [
                    (s1, len(login_events), "Total Logins",    "var(--indigo-accent)"),
                    (s2, unique_users,      "Unique Users",    "var(--purple-accent)"),
                    (s3, unique_ips if unique_ips else "—", "Unique IPs", "var(--teal-accent, #0D9488)"),
                ]:
                    with col:
                        st.markdown(
                            f'<div style="background:var(--bg-surface);border:1px solid var(--border);border-radius:8px;'
                            f'padding:0.9rem 1.2rem;margin-bottom:1rem;">'
                            f'<div style="font-size:1.6rem;font-weight:800;color:{clr};line-height:1;">{val}</div>'
                            f'<div style="font-size:0.65rem;color:var(--text-dim);margin-top:0.3rem;font-weight:600;'
                            f'text-transform:uppercase;letter-spacing:0.06em;">{lbl}</div>'
                            f'</div>',
                            unsafe_allow_html=True,
                        )

                # Login event list
                rows_html = ""
                for event in login_events:
                    actor     = event.get("actor", "?")
                    details   = event.get("details", {})
                    ip        = details.get("ip", "—")
                    role      = details.get("role", "")
                    ts_raw    = event["created_at"]
                    ts_disp   = ts_raw[:19].replace("T", " ")
                    ts_rel    = relative_time(ts_raw)
                    role_badge = (
                        f'<span style="font-size:0.6rem;font-weight:600;padding:1px 6px;border-radius:3px;'
                        f'background:{"rgba(124,58,237,0.12)" if role=="admin" else "rgba(99,102,241,0.1)"};'
                        f'color:{"var(--purple-accent)" if role=="admin" else "var(--indigo-accent)"};'
                        f'text-transform:uppercase;letter-spacing:0.04em;">{role}</span>'
                        if role else ""
                    )
                    rows_html += (
                        f'<div style="display:flex;align-items:center;gap:12px;padding:10px 16px;'
                        f'border-bottom:1px solid var(--border);background:var(--bg-surface);">'
                        f'<span style="width:28px;height:28px;border-radius:6px;display:inline-flex;align-items:center;'
                        f'justify-content:center;flex-shrink:0;background:rgba(99,102,241,0.1);color:var(--indigo-accent);">'
                        f'<span style="width:14px;height:14px;display:inline-flex;">{ICON_CLOCK}</span></span>'
                        f'<div style="flex:1;min-width:0;">'
                        f'<div style="font-size:0.82rem;color:var(--text-primary);font-weight:600;">'
                        f'{actor} {role_badge}</div>'
                        f'<div style="font-size:0.7rem;color:var(--text-dim);font-family:JetBrains Mono,monospace;margin-top:1px;">'
                        f'{ip}</div>'
                        f'</div>'
                        f'<div style="text-align:right;flex-shrink:0;">'
                        f'<div style="font-size:0.72rem;color:var(--text-secondary);">{ts_disp}</div>'
                        f'<div style="font-size:0.65rem;color:var(--text-dim);font-family:JetBrains Mono,monospace;">{ts_rel}</div>'
                        f'</div>'
                        f'</div>'
                    )

                st.markdown(
                    f'<div style="border:1px solid var(--border);border-radius:10px;overflow:hidden;'
                    f'background:var(--bg-surface);margin-top:0.5rem;">'
                    f'{rows_html}</div>',
                    unsafe_allow_html=True,
                )


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    st.set_page_config(
        page_title="Detection Engineering Hub",
        page_icon="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='%237C3AED'><path d='M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z'/></svg>",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_css()

    if not st.session_state.get("token"):
        login_page()
        return

    # Sidebar
    with st.sidebar:
        # Brand
        st.markdown(
            f'<div class="sidebar-brand">'
            f'<div class="sidebar-logo"><span style="color:var(--purple-accent);">{ICON_SHIELD}</span></div>'
            f'<div>'
            f'<div class="sidebar-brand-name">Detection Engineering Hub</div>'
            f'<div class="sidebar-brand-sub">// release_console</div>'
            f'</div>'
            f'</div>', unsafe_allow_html=True)

        # User
        uname = st.session_state.get("username", "?")
        role = st.session_state.get("role", "?")
        initial = uname[0].upper() if uname else "?"
        st.markdown(
            f'<div class="user-pill">'
            f'<div class="user-avatar">{initial}</div>'
            f'<div>'
            f'<div class="user-name">{uname}</div>'
            f'<div class="user-role-inline"><span class="badge badge-role">{role}</span></div>'
            f'</div>'
            f'</div>', unsafe_allow_html=True)

        current_page = st.session_state.get("page", "dashboard")
        pages = ["dashboard", "upload", "history", "compare", "statistics", "validation", "virustotal", "confluence"]
        labels = {"dashboard": "Dashboard", "upload": "New Release",
                  "history": "History", "compare": "Compare",
                  "statistics": "Statistics", "validation": "Syntax Validation",
                  "virustotal": "VT Retrohunt", "confluence": "Knowledge Base"}
        icons = {"dashboard": "\u25A0", "upload": "\u25B2",
                 "history": "\u25CF", "compare": "\u25C6",
                 "statistics": "\u25A3", "validation": "\u2714",
                 "virustotal": "\u25D5", "confluence": "\u25A6"}

        # Role-based visibility
        if role not in ("researcher", "release_manager", "admin"):
            pages = [p for p in pages if p != "upload"]
        if role == "tam":
            # TAM sees only: statistics, history, confluence
            pages = ["statistics", "history", "confluence"]
        elif role not in ("researcher", "release_manager", "admin", "manager"):
            pages = [p for p in pages if p != "virustotal"]
        if role == "admin":
            pages.append("admin")
            labels["admin"] = "Admin"
            icons["admin"] = "\u2699"

        for p in pages:
            is_active = (current_page == p) or (current_page == "release_detail" and p == "dashboard")
            if is_active:
                st.markdown(
                    f'<div class="nav-active" style="padding:0.5rem 0.85rem;'
                    f'margin-bottom:2px;font-family:Inter,sans-serif;">'
                    f'{icons.get(p, "")} &nbsp;{labels[p]}</div>',
                    unsafe_allow_html=True)
            else:
                if st.button(f"{icons.get(p, '')}  {labels[p]}", key=f"nav_{p}", use_container_width=True):
                    st.session_state.pop("parse_result", None)
                    st.session_state.pop("compare_result", None)
                    st.session_state.pop("_cmp_cache_key", None)
                    st.session_state.page = p
                    st.rerun()

        st.markdown("---")
        if st.button("Sign Out", use_container_width=True):
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            st.rerun()

    # Routing
    route = {
        "dashboard": dashboard_page,
        "upload": upload_page,
        "release_detail": release_detail_page,
        "history": history_page,
        "compare": compare_page,
        "admin": admin_page,
        "statistics": statistics_page,
        "validation": validation_page,
        "virustotal": virustotal_page,
        "confluence": confluence_page,
    }
    route.get(st.session_state.get("page", "dashboard"), dashboard_page)()


if __name__ == "__main__":
    main()
