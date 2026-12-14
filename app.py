import html

import pandas as pd
import streamlit as st

from DSS2 import (
    DEFAULT_PROBLEM_DATA,
    calculate_decision_matrix,
    calculate_decision_tree,
    compare_techniques,
)

st.set_page_config(page_title="Decision Support System", page_icon="🎯", layout="wide")

D = DEFAULT_PROBLEM_DATA
DEFAULT_ALTS = list(D["matrix_alternatives"])
DO_NOTHING = "Do Nothing"  # evaluated in the Decision Tree only
DEFAULT_ROOT_LABEL = "Decision"  # fixed text of the root box in the tree diagram
RESERVED_NAMES = {"criterion", "type", "weight"}

# ---------------------------------------------------------------- theme state
if "theme_mode" not in st.session_state:
    st.session_state["theme_mode"] = "dark"


def toggle_theme_mode():
    st.session_state["theme_mode"] = (
        "light" if st.session_state["theme_mode"] == "dark" else "dark"
    )


top_left, top_right = st.columns([5.8, 1.7])
with top_right:
    st.button(
        "☀️ Light Mode" if st.session_state["theme_mode"] == "dark" else "🌙 Dark Mode",
        key="theme_mode_btn",
        type="secondary",
        use_container_width=True,
        on_click=toggle_theme_mode,
    )

IS_DARK = st.session_state["theme_mode"] == "dark"

# ---------------------------------------------------------------- dynamic CSS
if IS_DARK:
    THEME_CSS = """
    <style>
    html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"] {
        background:
            radial-gradient(circle at 12% 8%, rgba(56, 189, 248, 0.09), transparent 36%),
            radial-gradient(circle at 88% 12%, rgba(168, 85, 247, 0.11), transparent 38%),
            #070b14 !important;
        color: #f1f5f9 !important;
    }
    [data-testid="stHeader"] {
        background: rgba(7, 11, 20, 0.85) !important;
        backdrop-filter: blur(8px);
    }
    h1, h2, h3, h4, h5, h6,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li,
    [data-testid="stMarkdownContainer"] span,
    [data-testid="stMarkdownContainer"] strong {
        color: #f8fafc !important;
    }
    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p,
    .stCaption {
        color: #cbd5e1 !important;
        opacity: 1 !important;
    }
    [data-testid="stWidgetLabel"],
    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] label,
    [data-testid="stCheckbox"] label,
    [data-testid="stCheckbox"] p,
    [data-testid="stCheckbox"] span,
    [data-testid="stSlider"] label,
    [data-testid="stSlider"] p,
    [data-testid="stToggle"] label,
    [data-testid="stToggle"] p {
        color: #e2e8f0 !important;
        font-weight: 600 !important;
    }

    /* Bordered theme switcher button (Dark Mode) */
    .st-key-theme_mode_btn button {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%) !important;
        color: #f8fafc !important;
        border: 2px solid #38bdf8 !important;
        border-radius: 12px !important;
        padding: 0.45rem 0.9rem !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.45), 0 0 12px rgba(56, 189, 248, 0.25) !important;
        transition: all 0.2s ease !important;
    }
    .st-key-theme_mode_btn button:hover {
        background: linear-gradient(135deg, #0f172a 0%, #1e3a5f 100%) !important;
        border-color: #7dd3fc !important;
        color: #ffffff !important;
        transform: translateY(-1px);
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        background: linear-gradient(180deg, rgba(15, 23, 42, 0.92), rgba(10, 16, 30, 0.96)) !important;
        border: 1px solid rgba(148, 163, 184, 0.24) !important;
        border-radius: 16px !important;
        padding: 0.45rem 0.55rem;
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.38);
    }
    .tech-card {
        border-radius: 14px;
        padding: 1rem 1.15rem;
        background: linear-gradient(180deg, rgba(15, 23, 42, 0.95), rgba(9, 14, 26, 0.98));
        border: 1px solid rgba(148, 163, 184, 0.22);
        margin-bottom: 0.75rem;
        transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
    }
    .tech-card:hover { transform: translateY(-2px); }
    .tech-card-matrix {
        border-top: 3px solid #22d3ee !important;
        border-color: rgba(34, 211, 238, 0.42);
        box-shadow: 0 10px 24px rgba(0, 0, 0, 0.35), 0 0 18px rgba(34, 211, 238, 0.10);
    }
    .tech-card-tree {
        border-top: 3px solid #a855f7 !important;
        border-color: rgba(168, 85, 247, 0.45);
        box-shadow: 0 10px 24px rgba(0, 0, 0, 0.35), 0 0 18px rgba(168, 85, 247, 0.12);
    }
    .tech-card-title { font-size: 1.05rem; font-weight: 800; color: #ffffff !important; margin-bottom: 0.35rem; }
    .tech-card-desc {
        color: #cbd5e1 !important; font-size: 0.9rem; line-height: 1.45;
        margin: 0 0 0.75rem 0; padding-bottom: 0.65rem;
        border-bottom: 1px solid rgba(148, 163, 184, 0.16);
    }
    .tech-pill-matrix {
        display: inline-block; font-size: 0.76rem; font-weight: 700; color: #67e8f9 !important;
        background: rgba(8, 145, 178, 0.18); border: 1px solid rgba(34, 211, 238, 0.35);
        border-radius: 999px; padding: 2px 10px;
    }
    .tech-pill-tree {
        display: inline-block; font-size: 0.76rem; font-weight: 700; color: #d8b4fe !important;
        background: rgba(126, 34, 206, 0.22); border: 1px solid rgba(168, 85, 247, 0.4);
        border-radius: 999px; padding: 2px 10px;
    }
    .hero {
        text-align: center; padding: 1.5rem 1.4rem; margin-bottom: 1.25rem; border-radius: 16px;
        background:
            radial-gradient(circle at 18% 50%, rgba(34, 211, 238, 0.20), transparent 45%),
            radial-gradient(circle at 82% 45%, rgba(139, 92, 246, 0.26), transparent 48%),
            linear-gradient(125deg, #0b1528 0%, #11182c 52%, #1b1230 100%);
        border: 1px solid rgba(125, 211, 252, 0.28);
        box-shadow: 0 14px 34px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.08);
    }
    .hero h1 { margin: 0 0 0.35rem 0; font-size: 2rem; font-weight: 800; color: #ffffff !important; }
    .hero p { color: #e2e8f0 !important; opacity: 0.95; margin: 0; font-size: 0.98rem; }
    .step-badge {
        display: inline-block; background: linear-gradient(135deg, #06b6d4, #6366f1);
        color: #ffffff !important; border-radius: 8px; padding: 2px 11px; font-weight: 700;
        margin-right: 10px; box-shadow: 0 4px 12px rgba(99, 102, 241, 0.35);
    }
    .step-title { font-size: 1.22rem; font-weight: 700; color: #ffffff !important; }
    .best-card {
        border-radius: 16px; padding: 1.15rem 1.45rem;
        background:
            radial-gradient(circle at 92% 20%, rgba(168, 85, 247, 0.25), transparent 45%),
            linear-gradient(135deg, rgba(14, 165, 233, 0.18), rgba(124, 58, 237, 0.22));
        border: 1px solid rgba(139, 92, 246, 0.6);
        box-shadow: 0 0 24px rgba(124, 58, 237, 0.18), inset 0 1px 0 rgba(255, 255, 255, 0.08);
        margin-bottom: 0.75rem; transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .best-card:hover {
        transform: translateY(-1px);
        box-shadow: 0 10px 28px rgba(99, 102, 241, 0.24), inset 0 1px 0 rgba(255, 255, 255, 0.1) !important;
    }
    .best-card .label { font-size: 0.74rem; letter-spacing: 0.09em; color: #7dd3fc !important; font-weight: 700; text-transform: uppercase; }
    .best-card .name { font-size: 1.65rem; font-weight: 800; margin: 0.2rem 0; color: #ffffff !important; }
    .best-card .note { color: #e2e8f0 !important; font-size: 0.92rem; font-variant-numeric: tabular-nums; }

    /* Flexible Result Table (Dark Mode) */
    .flex-table-wrap {
        width: 100%;
        overflow-x: auto;
        overflow-y: visible;
        border: 1px solid rgba(148, 163, 184, 0.28);
        border-radius: 12px;
        background: #0b1220;
        margin: 0.35rem 0 0.85rem 0;
    }
    .flex-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.9rem;
        color: #f1f5f9;
    }
    .flex-table thead th {
        background: #131c31;
        color: #7dd3fc;
        font-weight: 700;
        text-align: left;
        padding: 0.65rem 0.85rem;
        border-bottom: 1.5px solid rgba(148, 163, 184, 0.28);
        white-space: nowrap;
    }
    .flex-table tbody td {
        padding: 0.65rem 0.85rem;
        border-bottom: 1px solid rgba(148, 163, 184, 0.16);
        vertical-align: top;
        color: #f8fafc;
        font-variant-numeric: tabular-nums;
    }
    .flex-table tbody tr:last-child td {
        border-bottom: none;
    }
    .flex-table tbody tr:hover td {
        background: rgba(56, 189, 248, 0.06);
    }
    .flex-steps-cell {
        line-height: 1.55;
        min-width: 240px;
    }
    .flex-step-line {
        display: block;
        padding: 1px 0;
    }
    .flex-step-total {
        display: block;
        margin-top: 4px;
        padding-top: 4px;
        border-top: 1px dashed rgba(125, 211, 252, 0.35);
        font-weight: 800;
        color: #38bdf8;
    }

    div[data-baseweb="input"] > div, div[data-baseweb="select"] > div {
        background-color: #0f172a !important;
        border: 1px solid rgba(148, 163, 184, 0.34) !important;
        border-radius: 10px !important;
        transition: all 0.2s ease !important;
    }
    div[data-baseweb="input"] > div:hover, div[data-baseweb="select"] > div:hover {
        border-color: rgba(56, 189, 248, 0.65) !important;
    }
    div[data-baseweb="input"] input, div[data-baseweb="select"] span, div[data-baseweb="select"] div {
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }
    div[data-baseweb="input"] input::placeholder {
        color: #64748b !important;
        -webkit-text-fill-color: #64748b !important;
    }
    [data-testid="stNumberInputStepDown"], [data-testid="stNumberInputStepUp"] {
        background-color: #1e293b !important; color: #f8fafc !important;
        border-color: rgba(148, 163, 184, 0.3) !important;
    }
    button[data-baseweb="tab"] { color: #cbd5e1 !important; font-weight: 600 !important; }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #38bdf8 !important; border-bottom: 2px solid #38bdf8 !important;
    }
    [data-testid="stProgress"] p { color: #f1f5f9 !important; font-weight: 600 !important; font-variant-numeric: tabular-nums; }
    .stButton > button[kind="secondary"] {
        background-color: #162033 !important;
        color: #f8fafc !important;
        border: 1.5px solid rgba(148, 163, 184, 0.48) !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.28) !important;
        transition: all 0.2s ease !important;
    }
    .stButton > button[kind="secondary"]:hover {
        background-color: #1e293b !important;
        border-color: #38bdf8 !important;
        color: #7dd3fc !important;
        transform: translateY(-1px);
    }
    </style>
    """
else:
    THEME_CSS = """
    <style>
    html, body, [data-testid="stAppViewContainer"], [data-testid="stApp"] {
        background:
            radial-gradient(circle at 12% 8%, rgba(14, 165, 233, 0.08), transparent 38%),
            radial-gradient(circle at 88% 12%, rgba(139, 92, 246, 0.08), transparent 40%),
            #f4f7fb !important;
        color: #0f172a !important;
    }
    [data-testid="stHeader"] {
        background: rgba(244, 247, 251, 0.88) !important;
        backdrop-filter: blur(8px);
    }
    h1, h2, h3, h4, h5, h6,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li,
    [data-testid="stMarkdownContainer"] span,
    [data-testid="stMarkdownContainer"] strong {
        color: #0f172a !important;
    }
    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p,
    .stCaption {
        color: #475569 !important;
        opacity: 1 !important;
    }
    [data-testid="stWidgetLabel"],
    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] label,
    [data-testid="stCheckbox"] label,
    [data-testid="stCheckbox"] p,
    [data-testid="stCheckbox"] span,
    [data-testid="stSlider"] label,
    [data-testid="stSlider"] p,
    [data-testid="stToggle"] label,
    [data-testid="stToggle"] p {
        color: #0f172a !important;
        font-weight: 700 !important;
    }

    /* Bordered theme switcher button (Light Mode) */
    .st-key-theme_mode_btn button {
        background: linear-gradient(135deg, #ffffff 0%, #eef2ff 100%) !important;
        color: #0f172a !important;
        border: 2px solid #4f46e5 !important;
        border-radius: 12px !important;
        padding: 0.45rem 0.9rem !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 12px rgba(79, 70, 229, 0.16) !important;
        transition: all 0.2s ease !important;
    }
    .st-key-theme_mode_btn button:hover {
        background: linear-gradient(135deg, #eef2ff 0%, #e0e7ff 100%) !important;
        border-color: #3730a3 !important;
        color: #1e1b4b !important;
        transform: translateY(-1px);
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        background: #ffffff !important;
        border: 1.5px solid #cbd5e1 !important;
        border-radius: 16px !important;
        padding: 0.45rem 0.55rem;
        box-shadow: 0 8px 22px rgba(15, 23, 42, 0.06);
    }
    .tech-card {
        border-radius: 14px;
        padding: 1rem 1.15rem;
        background: #f8fafc;
        border: 1.5px solid #cbd5e1;
        margin-bottom: 0.75rem;
        transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
    }
    .tech-card:hover { transform: translateY(-2px); }
    .tech-card-matrix {
        border-top: 3px solid #0284c7 !important;
        border-color: #7dd3fc;
        box-shadow: 0 6px 16px rgba(2, 132, 199, 0.08);
    }
    .tech-card-tree {
        border-top: 3px solid #7c3aed !important;
        border-color: #c4b5fd;
        box-shadow: 0 6px 16px rgba(124, 58, 237, 0.08);
    }
    .tech-card-title { font-size: 1.05rem; font-weight: 800; color: #0f172a !important; margin-bottom: 0.35rem; }
    .tech-card-desc {
        color: #334155 !important; font-size: 0.9rem; line-height: 1.45;
        margin: 0 0 0.75rem 0; padding-bottom: 0.65rem;
        border-bottom: 1px solid #e2e8f0;
    }
    .tech-pill-matrix {
        display: inline-block; font-size: 0.76rem; font-weight: 700; color: #0369a1 !important;
        background: #e0f2fe; border: 1px solid #7dd3fc;
        border-radius: 999px; padding: 2px 10px;
    }
    .tech-pill-tree {
        display: inline-block; font-size: 0.76rem; font-weight: 700; color: #6d28d9 !important;
        background: #ede9fe; border: 1px solid #c4b5fd;
        border-radius: 999px; padding: 2px 10px;
    }
    .hero {
        text-align: center; padding: 1.5rem 1.4rem; margin-bottom: 1.25rem; border-radius: 16px;
        background:
            radial-gradient(circle at 18% 50%, rgba(14, 165, 233, 0.14), transparent 45%),
            radial-gradient(circle at 82% 45%, rgba(139, 92, 246, 0.14), transparent 48%),
            linear-gradient(125deg, #ffffff 0%, #f0f9ff 52%, #f5f3ff 100%);
        border: 1.5px solid #bae6fd;
        box-shadow: 0 10px 26px rgba(15, 23, 42, 0.07);
    }
    .hero h1 { margin: 0 0 0.35rem 0; font-size: 2rem; font-weight: 800; color: #0f172a !important; }
    .hero p { color: #334155 !important; margin: 0; font-size: 0.98rem; }
    .step-badge {
        display: inline-block; background: linear-gradient(135deg, #0284c7, #6366f1);
        color: #ffffff !important; border-radius: 8px; padding: 2px 11px; font-weight: 700;
        margin-right: 10px; box-shadow: 0 4px 10px rgba(99, 102, 241, 0.25);
    }
    .step-title { font-size: 1.22rem; font-weight: 700; color: #0f172a !important; }
    .best-card {
        border-radius: 16px; padding: 1.15rem 1.45rem;
        background:
            radial-gradient(circle at 92% 20%, rgba(139, 92, 246, 0.14), transparent 45%),
            linear-gradient(135deg, #e0f2fe, #ede9fe);
        border: 1.5px solid #8b5cf6;
        box-shadow: 0 8px 20px rgba(124, 58, 237, 0.10);
        margin-bottom: 0.75rem; transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .best-card:hover { transform: translateY(-1px); }
    .best-card .label { font-size: 0.74rem; letter-spacing: 0.09em; color: #0369a1 !important; font-weight: 700; text-transform: uppercase; }
    .best-card .name { font-size: 1.65rem; font-weight: 800; margin: 0.2rem 0; color: #0f172a !important; }
    .best-card .note { color: #334155 !important; font-size: 0.92rem; font-variant-numeric: tabular-nums; }

    /* Flexible Result Table (Light Mode) */
    .flex-table-wrap {
        width: 100%;
        overflow-x: auto;
        overflow-y: visible;
        border: 1.5px solid #cbd5e1;
        border-radius: 12px;
        background: #ffffff;
        margin: 0.35rem 0 0.85rem 0;
    }
    .flex-table {
        width: 100%;
        border-collapse: collapse;
        font-size: 0.9rem;
        color: #0f172a;
    }
    .flex-table thead th {
        background: #f1f5f9;
        color: #0369a1;
        font-weight: 800;
        text-align: left;
        padding: 0.65rem 0.85rem;
        border-bottom: 1.5px solid #cbd5e1;
        white-space: nowrap;
    }
    .flex-table tbody td {
        padding: 0.65rem 0.85rem;
        border-bottom: 1px solid #e2e8f0;
        vertical-align: top;
        color: #0f172a;
        font-variant-numeric: tabular-nums;
    }
    .flex-table tbody tr:last-child td {
        border-bottom: none;
    }
    .flex-table tbody tr:hover td {
        background: #f8fafc;
    }
    .flex-steps-cell {
        line-height: 1.55;
        min-width: 240px;
    }
    .flex-step-line {
        display: block;
        padding: 1px 0;
    }
    .flex-step-total {
        display: block;
        margin-top: 4px;
        padding-top: 4px;
        border-top: 1px dashed #94a3b8;
        font-weight: 800;
        color: #0369a1;
    }

    div[data-baseweb="input"] > div, div[data-baseweb="select"] > div {
        background-color: #ffffff !important;
        border: 1.5px solid #94a3b8 !important;
        border-radius: 10px !important;
        transition: all 0.2s ease !important;
    }
    div[data-baseweb="input"] > div:hover, div[data-baseweb="select"] > div:hover {
        border-color: #0284c7 !important;
    }
    div[data-baseweb="input"] input, div[data-baseweb="select"] span, div[data-baseweb="select"] div {
        color: #0f172a !important;
        -webkit-text-fill-color: #0f172a !important;
    }
    div[data-baseweb="input"] input::placeholder {
        color: #94a3b8 !important;
        -webkit-text-fill-color: #94a3b8 !important;
    }
    [data-testid="stNumberInputStepDown"], [data-testid="stNumberInputStepUp"] {
        background-color: #f1f5f9 !important; color: #0f172a !important;
        border-color: #94a3b8 !important;
    }
    button[data-baseweb="tab"] { color: #475569 !important; font-weight: 600 !important; }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #0284c7 !important; border-bottom: 2px solid #0284c7 !important;
    }
    [data-testid="stProgress"] p { color: #0f172a !important; font-weight: 600 !important; font-variant-numeric: tabular-nums; }
    .stButton > button[kind="secondary"] {
        background-color: #ffffff !important;
        color: #0f172a !important;
        border: 1.5px solid #64748b !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.08) !important;
        transition: all 0.2s ease !important;
    }
    .stButton > button[kind="secondary"]:hover {
        background-color: #f0f9ff !important;
        border-color: #0284c7 !important;
        color: #0369a1 !important;
        transform: translateY(-1px);
    }
    </style>
    """

COMMON_CSS = """
<style>
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #06b6d4 0%, #6366f1 55%, #9333ea 100%) !important;
    color: #ffffff !important;
    border: 1.5px solid rgba(255, 255, 255, 0.25) !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    box-shadow: 0 6px 18px rgba(99, 102, 241, 0.35);
    transition: all 0.2s ease !important;
}
.stButton > button[kind="primary"]:hover { filter: brightness(1.08); transform: translateY(-1px); }
.stButton > button[kind="primary"]:disabled { opacity: 0.45 !important; color: #cbd5e1 !important; }

[data-testid="stAlert"] {
    background-color: #f8fafc !important;
    border: 1.5px solid #94a3b8 !important;
    border-radius: 12px !important;
}
[data-testid="stAlert"] p,
[data-testid="stAlert"] li,
[data-testid="stAlert"] div,
[data-testid="stAlert"] span,
[data-testid="stAlert"] a {
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
    font-weight: 600 !important;
}
[data-testid="stAlert"] svg {
    fill: #0f172a !important;
    color: #0f172a !important;
}
</style>
<div class="hero">
  <h1>🎯 Make the Best Decision in Minutes</h1>
  <p>Define the problem, enter your data, apply the decision technique(s) you choose, and compare the results.</p>
</div>
"""

st.markdown(THEME_CSS + COMMON_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------- helpers
def default_at(values, i):
    return values[i] if i < len(values) else 0.0


def step_header(letter, title, subtitle=""):
    st.markdown(
        f'<span class="step-badge">{letter}</span><span class="step-title">{title}</span>',
        unsafe_allow_html=True,
    )
    if subtitle:
        st.caption(subtitle)


def best_card(label, name, note=""):
    return (
        f'<div class="best-card"><div class="label">{html.escape(label)}</div>'
        f'<div class="name">🏆 {html.escape(str(name))}</div>'
        f'<div class="note">{html.escape(note)}</div></div>'
    )


def technique_card(variant, title, desc, pill_text):
    card_cls = "tech-card-matrix" if variant == "matrix" else "tech-card-tree"
    pill_cls = "tech-pill-matrix" if variant == "matrix" else "tech-pill-tree"
    return (
        f'<div class="tech-card {card_cls}">'
        f'<div class="tech-card-title">{html.escape(title)}</div>'
        f'<p class="tech-card-desc">{html.escape(desc)}</p>'
        f'<span class="{pill_cls}">{html.escape(pill_text)}</span>'
        f"</div>"
    )


def render_flex_table(df, multiline_cols=None):
    """Renders a fully flexible HTML table that expands vertically without scrollbars
    and displays each step on its own line inside the same cell."""
    multiline_cols = set(multiline_cols or [])
    headers = "".join(f"<th>{html.escape(str(col))}</th>" for col in df.columns)
    body_rows = []
    for _, row in df.iterrows():
        cells = []
        for col in df.columns:
            val = "" if pd.isna(row[col]) else str(row[col])
            if col in multiline_cols:
                parts = [p for p in val.split("\n") if p.strip()]
                formatted_lines = []
                for p in parts:
                    if p.startswith("Total ="):
                        formatted_lines.append(f'<span class="flex-step-total">{html.escape(p)}</span>')
                    else:
                        formatted_lines.append(f'<span class="flex-step-line">{html.escape(p)}</span>')
                cells.append(f'<td class="flex-steps-cell">{"".join(formatted_lines)}</td>')
            else:
                cells.append(f"<td>{html.escape(val)}</td>")
        body_rows.append(f"<tr>{''.join(cells)}</tr>")

    table_html = (
        '<div class="flex-table-wrap">'
        '<table class="flex-table">'
        f"<thead><tr>{headers}</tr></thead>"
        f"<tbody>{''.join(body_rows)}</tbody>"
        "</table>"
        "</div>"
    )
    st.markdown(table_html, unsafe_allow_html=True)


def build_matrix_inputs(df, alternatives):
    scores, weights, types = {}, {}, {}
    for _, row in df.iterrows():
        name = "" if pd.isna(row["Criterion"]) else str(row["Criterion"]).strip()
        if not name:
            continue
        if name in scores:
            raise ValueError(f"Duplicate criterion name '{name}'.")
        types[name] = row["Type"] if pd.notna(row["Type"]) else "benefit"
        weights[name] = float(row["Weight"]) if pd.notna(row["Weight"]) else 0.0
        scores[name] = [float(row[a]) if pd.notna(row[a]) else 0.0 for a in alternatives]
    return scores, weights, types


def build_tree_inputs(df):
    df = df.fillna(0.0)
    return (
        df["Cost"].astype(float).tolist(),
        df["High Return"].astype(float).tolist(),
        df["Low Return"].astype(float).tolist(),
    )


def build_matrix_steps_df(m_res, matrix_inputs_tuple):
    df = m_res["results_df"].copy()
    if not matrix_inputs_tuple:
        return df
    alts, scores, weights, types = matrix_inputs_tuple
    alt_idx = {a: i for i, a in enumerate(alts)}

    steps_col = []
    for _, row in df.iterrows():
        alt = row["Alternative"]
        idx = alt_idx.get(alt)
        if idx is None:
            steps_col.append("")
            continue
        lines = []
        for crit, w in weights.items():
            raw_v = scores[crit][idx]
            ctype = types.get(crit, "benefit")
            eff_v = -raw_v if ctype == "cost" else raw_v
            w_val = eff_v * w
            if ctype == "cost":
                lines.append(f"{crit} (cost): (-{raw_v:g}) × {w:g} = {w_val:g}")
            else:
                lines.append(f"{crit} (benefit): {raw_v:g} × {w:g} = {w_val:g}")
        total_v = float(row["Total Score"])
        lines.append(f"Total = {total_v:g}")
        steps_col.append("\n".join(lines))

    df["Calculation Steps"] = steps_col
    return df


def build_tree_steps_df(t_res, tree_data):
    df = t_res["results_df"].copy()
    if not tree_data:
        return df
    t_alts, t_costs, t_highs, t_lows, p_high, _ = tree_data
    p_low = round(1.0 - p_high, 6)
    alt_idx = {a: i for i, a in enumerate(t_alts)}

    exp_formulas = []
    net_formulas = []
    for _, row in df.iterrows():
        alt = row["Alternative"]
        idx = alt_idx.get(alt)
        if idx is None:
            exp_formulas.append("")
            net_formulas.append("")
            continue
        c = t_costs[idx]
        h = t_highs[idx]
        l = t_lows[idx]
        exp_val = float(row["Expected Return"])
        net_val = float(row["Net EV"])
        exp_formulas.append(f"({p_high:g} × {h:g}) + ({p_low:g} × {l:g}) = {exp_val:g}")
        net_formulas.append(f"{exp_val:g} − {c:g} = {net_val:g}")

    df["Expected Return Steps"] = exp_formulas
    df["Net EV Steps"] = net_formulas
    return df


def render_ranking(df, score_col, title):
    st.markdown(f"**{title}**")
    values = df[score_col].astype(float)
    lo, hi = values.min(), values.max()
    for _, row in df.iterrows():
        s = float(row[score_col])
        frac = 1.0 if hi == lo else min(1.0, 0.05 + 0.95 * (s - lo) / (hi - lo))
        st.progress(frac, text=f"#{int(row['Rank'])}  {row['Alternative']}  —  {s:g}")


def esc(text):
    return str(text).replace('"', "'").replace("\\", "/")


def build_tree_dot(alts, costs, highs, lows, p_high, best, root_label, is_dark=True):
    p_low = round(1.0 - p_high, 6)
    bg = "#0b1220" if is_dark else "#f8fafc"
    font_main = "#f8fafc" if is_dark else "#0f172a"
    font_edge = "#cbd5e1" if is_dark else "#334155"
    edge_col = "#64748b" if is_dark else "#94a3b8"
    root_fill = "#312e81" if is_dark else "#e0e7ff"
    root_border = "#818cf8" if is_dark else "#6366f1"
    win_fill = "#0e7490" if is_dark else "#cffafe"
    win_border = "#22d3ee" if is_dark else "#0891b2"
    alt_fill = "#1e1b4b" if is_dark else "#ede9fe"
    alt_border = "#6366f1" if is_dark else "#7c3aed"
    leaf_fill = "#0f172a" if is_dark else "#ffffff"

    lines = [
        "digraph G {",
        f'  graph [rankdir=LR, bgcolor="{bg}", nodesep=0.35, ranksep=1.0];',
        f'  node [fontname="Helvetica", fontsize=11, style="filled,rounded", fontcolor="{font_main}", color="{edge_col}"];',
        f'  edge [fontname="Helvetica", fontsize=10, fontcolor="{font_edge}", color="{edge_col}"];',
        f'  D [label="{esc(root_label)}", shape=box, fillcolor="{root_fill}", color="{root_border}"];',
    ]
    for i, name in enumerate(alts):
        net = p_high * highs[i] + p_low * lows[i] - costs[i]
        fill, border = (win_fill, win_border) if name == best else (alt_fill, alt_border)
        lines.append(
            f'  A{i} [label="{esc(name)}\\nNet EV = {net:g}", shape=box, fillcolor="{fill}", color="{border}"];'
        )
        lines.append(f'  D -> A{i} [label="cost {costs[i]:g}"];')
        lines.append(
            f'  H{i} [label="High demand\\nreturn {highs[i]:g}", shape=box, fillcolor="{leaf_fill}", color="#38bdf8"];'
        )
        lines.append(
            f'  L{i} [label="Low demand\\nreturn {lows[i]:g}", shape=box, fillcolor="{leaf_fill}", color="#a855f7"];'
        )
        lines.append(f'  A{i} -> H{i} [label="p = {p_high:g}"];')
        lines.append(f'  A{i} -> L{i} [label="p = {p_low:g}"];')
    lines.append("}")
    return "\n".join(lines)


def format_matrix_summary(m_res):
    df = m_res["results_df"].sort_values("Rank")
    n_alts = len(df)
    lines = [f"**Decision Matrix ranking across {n_alts} alternatives:**\n"]
    for _, row in df.iterrows():
        lines.append(
            f"{int(row['Rank'])}. **{row['Alternative']}** — Total Score = **{float(row['Total Score']):g}**"
        )
    return "\n".join(lines)


def format_tree_summary(t_res, tree_data):
    df = t_res["results_df"].sort_values("Rank")
    n_alts = len(df)
    p_high = tree_data[4] if tree_data else 0.0
    p_low = round(1.0 - p_high, 6)
    lines = [
        f"**Decision Tree ranking across {n_alts} alternatives** (High demand p = {p_high:g}, Low demand p = {p_low:g}):\n"
    ]
    for _, row in df.iterrows():
        lines.append(
            f"{int(row['Rank'])}. **{row['Alternative']}** — Net EV = **{float(row['Net EV']):g}** (Expected Return = {float(row['Expected Return']):g})"
        )
    return "\n".join(lines)


def format_comparison_summary(m_res, t_res, cmp_res):
    m_df = m_res["results_df"].sort_values("Rank")
    t_df = t_res["results_df"].sort_values("Rank")

    header = (
        f"**Both techniques agree on '{cmp_res['matrix_best']}' as #1.**"
        if cmp_res["agreed"]
        else f"**Top choice differs:** Decision Matrix → **'{cmp_res['matrix_best']}'** vs. Decision Tree → **'{cmp_res['tree_best']}'**."
    )

    lines = [header, "", "**Decision Matrix Ranking:**"]
    for _, r in m_df.iterrows():
        lines.append(
            f"{int(r['Rank'])}. **{r['Alternative']}** — Total Score = {float(r['Total Score']):g}"
        )

    lines.extend(["", "**Decision Tree Ranking:**"])
    for _, r in t_df.iterrows():
        lines.append(
            f"{int(r['Rank'])}. **{r['Alternative']}** — Net EV = {float(r['Net EV']):g} (Expected Return = {float(r['Expected Return']):g})"
        )

    return "\n".join(lines)


def _make_initial_matrix_df(alts, use_default):
    rows = []
    if use_default:
        for crit in D["criteria_weights"]:
            row = {
                "Criterion": crit,
                "Type": D["criteria_types"][crit],
                "Weight": D["criteria_weights"][crit],
            }
            defaults = D["criteria_scores"][crit]
            for i, a in enumerate(alts):
                row[a] = default_at(defaults, i)
            rows.append(row)
    else:
        row = {"Criterion": "", "Type": "benefit", "Weight": 0.0}
        for a in alts:
            row[a] = 0.0
        rows.append(row)
    return pd.DataFrame(rows)


def matrix_inputs(alts, use_default=False, preset_gen=0):
    st.caption(
        "Each row is a criterion (e.g. Price, Quality, Time, Risk). Weight = importance. "
        "Type: 'benefit' = higher is better, 'cost' = lower is better (use it for Risk or Cost). "
        "Use the buttons below the table to add or remove criteria anytime."
    )

    if "matrix_table_gen" not in st.session_state:
        st.session_state["matrix_table_gen"] = 0

    sig = (preset_gen, tuple(alts), use_default)
    if st.session_state.get("matrix_base_sig") != sig:
        st.session_state["matrix_base_df"] = _make_initial_matrix_df(alts, use_default)
        st.session_state["matrix_base_sig"] = sig
        st.session_state["matrix_table_gen"] += 1

    base_df = st.session_state["matrix_base_df"]
    editor_key = f"matrix_{preset_gen}_{st.session_state['matrix_table_gen']}_" + "|".join(alts)
    dynamic_height = (len(base_df) + 2) * 35 + 12

    edited_df = st.data_editor(
        base_df,
        num_rows="dynamic",
        key=editor_key,
        use_container_width=True,
        height=dynamic_height,
        column_config={
            "Type": st.column_config.SelectboxColumn("Type", options=["benefit", "cost"], required=True),
            "Weight": st.column_config.NumberColumn("Weight", min_value=0.0),
        },
    )

    add_col, sel_col, del_col = st.columns([1.4, 3.2, 1.6])
    with add_col:
        if st.button("➕ Add Criterion", key=f"add_crit_{editor_key}", type="secondary", use_container_width=True):
            new_row = {"Criterion": "", "Type": "benefit", "Weight": 0.0}
            for a in alts:
                new_row[a] = 0.0
            st.session_state["matrix_base_df"] = pd.concat(
                [edited_df.reset_index(drop=True), pd.DataFrame([new_row])],
                ignore_index=True,
            )
            st.session_state["matrix_table_gen"] += 1
            st.rerun()

    row_labels = []
    for idx, r in edited_df.reset_index(drop=True).iterrows():
        c_name = "" if pd.isna(r["Criterion"]) else str(r["Criterion"]).strip()
        row_labels.append(f"Row {idx + 1}: {c_name if c_name else '(Unnamed criterion)'}")

    with sel_col:
        selected_idx = st.selectbox(
            "Select criterion to remove",
            options=list(range(len(row_labels))),
            format_func=lambda i: row_labels[i] if i < len(row_labels) else "",
            key=f"sel_crit_{editor_key}",
            label_visibility="collapsed",
            disabled=len(row_labels) <= 1,
        )

    with del_col:
        if st.button(
            "🗑️ Remove Criterion",
            key=f"del_crit_{editor_key}",
            type="secondary",
            use_container_width=True,
            disabled=len(row_labels) <= 1,
        ):
            updated = edited_df.reset_index(drop=True).drop(index=selected_idx).reset_index(drop=True)
            st.session_state["matrix_base_df"] = updated
            st.session_state["matrix_table_gen"] += 1
            st.rerun()

    return edited_df


def tree_inputs(alts, use_default=False, preset_gen=0):
    st.caption("For each alternative: its cost and the expected return if demand is high or low.")

    root_label = DEFAULT_ROOT_LABEL

    name_taken = DO_NOTHING.lower() in {a.lower() for a in alts}
    include_do_nothing = st.checkbox(
        f"Add the '{DO_NOTHING}' option (Decision Tree only)",
        value=use_default,
        disabled=name_taken,
        help="This option is evaluated in the Decision Tree only. It is not part of the Decision Matrix.",
    )
    add_do_nothing = include_do_nothing and not name_taken
    tree_alts = alts + [DO_NOTHING] if add_do_nothing else list(alts)

    tree_rows = []
    for i, a in enumerate(tree_alts):
        is_extra = add_do_nothing and i == len(alts)
        fill_default = use_default and not is_extra
        tree_rows.append(
            {
                "Alternative": a,
                "Cost": default_at(D["tree_costs"], i) if fill_default else 0.0,
                "High Return": default_at(D["tree_high_returns"], i) if fill_default else 0.0,
                "Low Return": default_at(D["tree_low_returns"], i) if fill_default else 0.0,
            }
        )

    tree_height = (len(tree_rows) + 1) * 35 + 10
    tree_df = st.data_editor(
        pd.DataFrame(tree_rows),
        key=f"tree_{preset_gen}_" + "|".join(tree_alts),
        disabled=["Alternative"],
        hide_index=True,
        use_container_width=True,
        height=tree_height,
    )
    default_prob = float(D["prob_high_demand"]) if use_default else 0.50
    prob_high = st.slider("Probability of high demand", 0.0, 1.0, default_prob, 0.05)
    st.caption(f"Probability of low demand = {1 - prob_high:.2f}")
    return tree_alts, tree_df, prob_high, root_label


# ------------------------------------------------------ Clear & Default handlers
if "data_mode" not in st.session_state:
    st.session_state["data_mode"] = "blank"
if "preset_gen" not in st.session_state:
    st.session_state["preset_gen"] = 0
if "company_input" not in st.session_state:
    st.session_state["company_input"] = ""
if "problem_input" not in st.session_state:
    st.session_state["problem_input"] = ""
if "n_alts_input" not in st.session_state:
    st.session_state["n_alts_input"] = 2
for _idx in range(8):
    if f"alt_{_idx}" not in st.session_state:
        st.session_state[f"alt_{_idx}"] = ""


def clear_all_inputs():
    st.session_state["data_mode"] = "blank"
    st.session_state["preset_gen"] += 1
    st.session_state["company_input"] = ""
    st.session_state["problem_input"] = ""
    st.session_state["n_alts_input"] = 2
    for idx in range(8):
        st.session_state[f"alt_{idx}"] = ""
    st.session_state.pop("matrix_base_sig", None)
    st.session_state.pop("dss", None)


def load_default_inputs():
    st.session_state["data_mode"] = "default"
    st.session_state["preset_gen"] += 1
    st.session_state["company_input"] = D["company_name"]
    st.session_state["problem_input"] = D["problem_title"]
    st.session_state["n_alts_input"] = len(DEFAULT_ALTS)
    for idx in range(8):
        st.session_state[f"alt_{idx}"] = DEFAULT_ALTS[idx] if idx < len(DEFAULT_ALTS) else ""
    st.session_state.pop("matrix_base_sig", None)
    st.session_state.pop("dss", None)


# ------------------------------------------------------ A. Problem Definition
use_default_data = st.session_state["data_mode"] == "default"
preset_gen = st.session_state["preset_gen"]

with st.container(border=True):
    hdr_col, clr_col, def_col = st.columns([5.2, 1, 1.1])
    with hdr_col:
        step_header("A", "Problem Definition", "Who is deciding, what is the problem, and what are the options?")
    with clr_col:
        st.button("🗑️ Clear", type="secondary", use_container_width=True, on_click=clear_all_inputs)
    with def_col:
        st.button("📥 Default", type="secondary", use_container_width=True, on_click=load_default_inputs)

    c1, c2 = st.columns(2)
    company_name = c1.text_input(
        "Company / Organization",
        placeholder="Enter company or organization name",
        key="company_input",
    )
    problem_title = c2.text_input(
        "Problem to solve",
        placeholder="Enter the decision problem",
        key="problem_input",
    )

    n_alts = int(
        st.number_input(
            "Number of alternatives",
            min_value=2,
            max_value=8,
            step=1,
            key="n_alts_input",
        )
    )
    name_cols = st.columns(min(n_alts, 4))
    alts = []
    for i in range(n_alts):
        alts.append(
            name_cols[i % len(name_cols)]
            .text_input(
                f"Alternative {i + 1}",
                placeholder=f"Enter Alternative {i + 1} name",
                key=f"alt_{i}",
            )
            .strip()
        )

if any(a == "" for a in alts):
    st.info("Enter a name for every alternative (or click 'Default' to load sample data).")
    st.stop()
if len({a.lower() for a in alts}) != len(alts):
    st.error("Alternative names must not be duplicated.")
    st.stop()
if any(a.lower() in RESERVED_NAMES for a in alts):
    st.error("Alternative names cannot be 'Criterion', 'Type' or 'Weight'.")
    st.stop()

# Containers are created in display order (B, then C) but filled C first,
# because the technique checkboxes in C decide what B shows.
cont_b = st.container(border=True)
cont_c = st.container(border=True)

# ------------------------------------------------ C. Apply Decision Techniques
with cont_c:
    step_header(
        "C",
        "Apply Decision Techniques",
        "Choose how to solve the problem: Decision Matrix, Decision Tree, or both (to compare them).",
    )
    t1, t2 = st.columns(2)
    with t1:
        st.markdown(
            technique_card(
                "matrix",
                "Decision Matrix",
                "Scores each alternative against weighted criteria (benefit / cost) and ranks them by total weighted score.",
                "Criteria-Based Scoring",
            ),
            unsafe_allow_html=True,
        )
        use_matrix = st.checkbox("Decision Matrix", value=True, key="use_matrix_cb")
    with t2:
        st.markdown(
            technique_card(
                "tree",
                "Decision Tree",
                "Uses probabilities, costs and returns to compute the Expected Return and Net EV (expected return − cost) of each alternative.",
                "Probability & EV Analysis",
            ),
            unsafe_allow_html=True,
        )
        use_tree = st.checkbox("Decision Tree", value=True, key="use_tree_cb")
    if not (use_matrix or use_tree):
        st.warning("Select at least one technique.")
    calculate = st.button("Calculate", type="primary", disabled=not (use_matrix or use_tree))

# ------------------------------------------------------------ B. Data Input
matrix_df = tree_df = prob_high = None
tree_alts = []
root_label = DEFAULT_ROOT_LABEL

with cont_b:
    step_header(
        "B",
        "Data Input",
        "Enter the data for the technique(s) you selected in Part C. You can change any number and press Calculate again.",
    )
    labels = []
    if use_matrix:
        labels.append("Criteria & scores (Decision Matrix)")
    if use_tree:
        labels.append("Costs, returns & probability (Decision Tree)")

    if not labels:
        st.info("Tick at least one technique in Part C to enter its data.")
    else:
        tabs = st.tabs(labels)
        pos = 0
        if use_matrix:
            with tabs[pos]:
                matrix_df = matrix_inputs(alts, use_default=use_default_data, preset_gen=preset_gen)
            pos += 1
        if use_tree:
            with tabs[pos]:
                tree_alts, tree_df, prob_high, root_label = tree_inputs(
                    alts, use_default=use_default_data, preset_gen=preset_gen
                )

current_sig = repr(
    (
        company_name,
        problem_title,
        alts,
        use_matrix,
        use_tree,
        matrix_df.to_dict("records") if matrix_df is not None else None,
        tree_alts,
        tree_df.to_dict("records") if tree_df is not None else None,
        prob_high,
        root_label,
    )
)

# ---------------------------------------------------------------- calculate
if calculate:
    try:
        matrix_res = tree_res = comparison = None
        matrix_data = None
        tree_data = None
        if use_matrix:
            scores, weights, types = build_matrix_inputs(matrix_df, alts)
            matrix_res = calculate_decision_matrix(
                alternatives=alts,
                criteria_scores=scores,
                criteria_weights=weights,
                criteria_types=types,
            )
            matrix_data = (list(alts), scores, weights, types)
        if use_tree:
            costs, highs, lows = build_tree_inputs(tree_df)
            tree_res = calculate_decision_tree(
                alternatives=tree_alts,
                costs=costs,
                high_demand_returns=highs,
                low_demand_returns=lows,
                prob_high_demand=prob_high,
            )
            tree_data = (list(tree_alts), costs, highs, lows, prob_high, root_label)
        if matrix_res is not None and tree_res is not None:
            comparison = compare_techniques(matrix_res, tree_res)
    except ValueError as err:
        st.error(str(err))
    else:
        st.session_state["dss"] = {
            "company": company_name.strip() or "Organization",
            "problem": problem_title.strip() or "Decision Problem",
            "matrix": matrix_res,
            "tree": tree_res,
            "comparison": comparison,
            "matrix_inputs": matrix_data,
            "tree_inputs": tree_data,
            "sig": current_sig,
        }

# ------------------------------------------------ D. Results & Recommendation
state = st.session_state.get("dss")
if state:
    m_res, t_res, cmp_res = state["matrix"], state["tree"], state["comparison"]

    with st.container(border=True):
        step_header("D", "Results & Recommendation")
        if state["sig"] != current_sig:
            st.warning("You changed the inputs or the techniques. Press Calculate to refresh the results.")

        st.markdown(f"### {state['company']}")
        st.caption(state["problem"])

        # --- recommended decision
        if cmp_res is not None and cmp_res["agreed"]:
            st.markdown(
                best_card("RECOMMENDED DECISION", cmp_res["matrix_best"], "Both techniques agree on this alternative."),
                unsafe_allow_html=True,
            )
        elif cmp_res is not None:
            b1, b2 = st.columns(2)
            b1.markdown(
                best_card("DECISION MATRIX SUGGESTS", cmp_res["matrix_best"], f"Total score {m_res['best_score']:g}"),
                unsafe_allow_html=True,
            )
            b2.markdown(
                best_card("DECISION TREE SUGGESTS", cmp_res["tree_best"], f"Net EV {t_res['best_net_ev']:g}"),
                unsafe_allow_html=True,
            )
        elif m_res is not None:
            st.markdown(
                best_card(
                    "RECOMMENDED DECISION",
                    m_res["best_alternative"],
                    f"Based on the Decision Matrix · total score {m_res['best_score']:g}",
                ),
                unsafe_allow_html=True,
            )
        elif t_res is not None:
            st.markdown(
                best_card(
                    "RECOMMENDED DECISION",
                    t_res["best_alternative"],
                    f"Based on the Decision Tree · Net EV {t_res['best_net_ev']:g}",
                ),
                unsafe_allow_html=True,
            )

        # --- ranking
        st.markdown("#### Ranking of alternatives")
        rank_cols = st.columns(int(m_res is not None) + int(t_res is not None))
        k = 0
        if m_res is not None:
            with rank_cols[k]:
                render_ranking(m_res["results_df"], "Total Score", "Decision Matrix")
            k += 1
        if t_res is not None:
            with rank_cols[k]:
                render_ranking(t_res["results_df"], "Net EV", "Decision Tree")

        # --- details with step-by-step calculations inside the tables
        tab_labels = []
        if m_res is not None:
            tab_labels.append("Decision Matrix")
        if t_res is not None:
            tab_labels.append("Decision Tree")
        if cmp_res is not None:
            tab_labels.append("Comparison")
        res_tabs = st.tabs(tab_labels)
        pos = 0

        if m_res is not None:
            with res_tabs[pos]:
                st.caption(
                    "Step-by-step formula: Total Score = Σ [ Effective Score × Weight ] "
                    "(benefit: +score; cost: −score)."
                )
                matrix_steps_df = build_matrix_steps_df(m_res, state.get("matrix_inputs"))
                render_flex_table(matrix_steps_df, multiline_cols=["Calculation Steps"])
                st.bar_chart(m_res["results_df"].set_index("Alternative")["Total Score"])
                st.info(format_matrix_summary(m_res))
            pos += 1

        if t_res is not None:
            with res_tabs[pos]:
                st.caption(
                    "Step-by-step formulas: Expected Return = (P_high × High Return) + (P_low × Low Return)  |  "
                    "Net EV = Expected Return − Cost."
                )
                tree_steps_df = build_tree_steps_df(t_res, state.get("tree_inputs"))
                render_flex_table(tree_steps_df)
                st.bar_chart(t_res["results_df"].set_index("Alternative")[["Expected Return", "Net EV"]])
                st.markdown("**Decision tree diagram**")
                t_alts, t_costs, t_highs, t_lows, t_p, t_root = state["tree_inputs"]
                st.graphviz_chart(
                    build_tree_dot(
                        t_alts,
                        t_costs,
                        t_highs,
                        t_lows,
                        t_p,
                        t_res["best_alternative"],
                        t_root,
                        is_dark=IS_DARK,
                    )
                )
                st.info(format_tree_summary(t_res, state["tree_inputs"]))
            pos += 1

        if cmp_res is not None:
            with res_tabs[pos]:
                render_flex_table(cmp_res["comparison_df"].astype(str))
                matrix_names = set(m_res["results_df"]["Alternative"])
                only_tree = [a for a in state["tree_inputs"][0] if a not in matrix_names]
                if only_tree:
                    st.caption(
                        f"{', '.join(only_tree)}: evaluated in the Decision Tree only, "
                        "so it has no Decision Matrix rank."
                    )
                if cmp_res["agreed"]:
                    st.success(format_comparison_summary(m_res, t_res, cmp_res))
                else:
                    st.warning(format_comparison_summary(m_res, t_res, cmp_res))
                    st.caption(
                        "Differences are normal: the Decision Matrix relies on criterion weights and scores, "
                        "whereas the Decision Tree relies on probabilities, returns, and cost (Net EV)."
                    )
