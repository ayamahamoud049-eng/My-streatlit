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
DEFAULT_ROOT_LABEL = "Decision"  # fixed text of the yellow box in the tree diagram
RESERVED_NAMES = {"criterion", "type", "weight"}

st.markdown(
    """
<style>
/* Global Dark Analytical Theme with Visual Polish */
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

/* Typography Clarity */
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

/* Widget Labels & Controls */
[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label,
[data-testid="stCheckbox"] label,
[data-testid="stCheckbox"] p,
[data-testid="stCheckbox"] span,
[data-testid="stSlider"] label,
[data-testid="stSlider"] p {
    color: #e2e8f0 !important;
    font-weight: 600 !important;
}

/* Container Cards */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(180deg, rgba(15, 23, 42, 0.92), rgba(10, 16, 30, 0.96)) !important;
    border: 1px solid rgba(148, 163, 184, 0.22) !important;
    border-radius: 16px !important;
    padding: 0.45rem 0.55rem;
    box-shadow: 0 12px 28px rgba(0, 0, 0, 0.38);
}

/* Section C Technique Cards (Matrix vs Tree) */
.tech-card {
    border-radius: 14px;
    padding: 1rem 1.15rem;
    background: linear-gradient(180deg, rgba(15, 23, 42, 0.95), rgba(9, 14, 26, 0.98));
    border: 1px solid rgba(148, 163, 184, 0.22);
    margin-bottom: 0.75rem;
    transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}
.tech-card:hover {
    transform: translateY(-2px);
}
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
.tech-card-title {
    font-size: 1.05rem;
    font-weight: 800;
    color: #ffffff !important;
    margin-bottom: 0.35rem;
}
.tech-card-desc {
    color: #cbd5e1 !important;
    font-size: 0.9rem;
    line-height: 1.45;
    margin: 0 0 0.75rem 0;
    padding-bottom: 0.65rem;
    border-bottom: 1px solid rgba(148, 163, 184, 0.16);
}
.tech-pill-matrix {
    display: inline-block;
    font-size: 0.76rem;
    font-weight: 700;
    color: #67e8f9 !important;
    background: rgba(8, 145, 178, 0.18);
    border: 1px solid rgba(34, 211, 238, 0.35);
    border-radius: 999px;
    padding: 2px 10px;
}
.tech-pill-tree {
    display: inline-block;
    font-size: 0.76rem;
    font-weight: 700;
    color: #d8b4fe !important;
    background: rgba(126, 34, 206, 0.22);
    border: 1px solid rgba(168, 85, 247, 0.4);
    border-radius: 999px;
    padding: 2px 10px;
}

/* Hero Section */
.hero {
    text-align: center;
    padding: 1.5rem 1.4rem;
    margin-bottom: 1.25rem;
    border-radius: 16px;
    background:
        radial-gradient(circle at 18% 50%, rgba(34, 211, 238, 0.20), transparent 45%),
        radial-gradient(circle at 82% 45%, rgba(139, 92, 246, 0.26), transparent 48%),
        linear-gradient(125deg, #0b1528 0%, #11182c 52%, #1b1230 100%);
    border: 1px solid rgba(125, 211, 252, 0.28);
    box-shadow: 0 14px 34px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.08);
}
.hero h1 {
    margin: 0 0 0.35rem 0;
    font-size: 2rem;
    font-weight: 800;
    color: #ffffff !important;
    letter-spacing: -0.01em;
}
.hero p {
    color: #e2e8f0 !important;
    opacity: 0.95;
    margin: 0;
    font-size: 0.98rem;
}

/* Step Badges */
.step-badge {
    display: inline-block;
    background: linear-gradient(135deg, #06b6d4, #6366f1);
    color: #ffffff !important;
    border-radius: 8px;
    padding: 2px 11px;
    font-weight: 700;
    margin-right: 10px;
    box-shadow: 0 4px 12px rgba(99, 102, 241, 0.35);
}
.step-title {
    font-size: 1.22rem;
    font-weight: 700;
    color: #ffffff !important;
}

/* Recommendation Best Card with Subtle Glow */
.best-card {
    border-radius: 16px;
    padding: 1.15rem 1.45rem;
    background:
        radial-gradient(circle at 92% 20%, rgba(168, 85, 247, 0.25), transparent 45%),
        linear-gradient(135deg, rgba(14, 165, 233, 0.18), rgba(124, 58, 237, 0.22));
    border: 1px solid rgba(139, 92, 246, 0.6);
    box-shadow: 0 0 24px rgba(124, 58, 237, 0.18), inset 0 1px 0 rgba(255, 255, 255, 0.08);
    margin-bottom: 0.75rem;
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}
.best-card:hover {
    transform: translateY(-1px);
    box-shadow: 0 10px 28px rgba(99, 102, 241, 0.24), inset 0 1px 0 rgba(255, 255, 255, 0.1) !important;
}
.best-card .label {
    font-size: 0.74rem;
    letter-spacing: 0.09em;
    color: #7dd3fc !important;
    font-weight: 700;
    text-transform: uppercase;
}
.best-card .name {
    font-size: 1.65rem;
    font-weight: 800;
    margin: 0.2rem 0;
    color: #ffffff !important;
}
.best-card .note {
    color: #e2e8f0 !important;
    font-size: 0.92rem;
    font-variant-numeric: tabular-nums;
}

/* Inputs, Number Steppers, and Dropdowns */
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div,
.stButton > button[kind="primary"] {
    transition: all 0.2s ease !important;
}
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div {
    background-color: #0f172a !important;
    border: 1px solid rgba(148, 163, 184, 0.3) !important;
    border-radius: 10px !important;
}
div[data-baseweb="input"] > div:hover,
div[data-baseweb="select"] > div:hover {
    border-color: rgba(56, 189, 248, 0.55) !important;
}
div[data-baseweb="input"] input,
div[data-baseweb="select"] span,
div[data-baseweb="select"] div {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}
[data-testid="stNumberInputStepDown"],
[data-testid="stNumberInputStepUp"] {
    background-color: #1e293b !important;
    color: #f8fafc !important;
    border-color: rgba(148, 163, 184, 0.25) !important;
}

/* Primary & Secondary Buttons */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #06b6d4 0%, #6366f1 55%, #9333ea 100%) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    box-shadow: 0 6px 18px rgba(99, 102, 241, 0.38);
}
.stButton > button[kind="primary"]:hover {
    filter: brightness(1.1);
}
.stButton > button[kind="primary"]:disabled {
    opacity: 0.45 !important;
    color: #cbd5e1 !important;
}

/* Tabs */
button[data-baseweb="tab"] {
    color: #cbd5e1 !important;
    font-weight: 600 !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
    color: #38bdf8 !important;
    border-bottom: 2px solid #38bdf8 !important;
}

/* Alerts (Info, Warning, Success, Error): clear black text on light surface */
[data-testid="stAlert"] {
    background-color: #f8fafc !important;
    border: 1px solid #94a3b8 !important;
    border-radius: 12px !important;
}
[data-testid="stAlert"] p,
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

/* Progress Bars */
[data-testid="stProgress"] p {
    color: #f1f5f9 !important;
    font-weight: 600 !important;
    font-variant-numeric: tabular-nums;
}
</style>
<div class="hero">
  <h1>🎯 Make the Best Decision in Minutes</h1>
  <p>Define the problem, enter your data, apply the decision technique(s) you choose, and compare the results.</p>
</div>
""",
    unsafe_allow_html=True,
)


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


def build_tree_dot(alts, costs, highs, lows, p_high, best, root_label):
    p_low = round(1.0 - p_high, 6)
    lines = [
        "digraph G {",
        '  graph [rankdir=LR, bgcolor="#0b1220", nodesep=0.35, ranksep=1.0];',
        '  node [fontname="Helvetica", fontsize=11, style="filled,rounded", fontcolor="#f8fafc", color="#64748b"];',
        '  edge [fontname="Helvetica", fontsize=10, fontcolor="#cbd5e1", color="#64748b"];',
        f'  D [label="{esc(root_label)}", shape=box, fillcolor="#312e81", color="#818cf8"];',
    ]
    for i, name in enumerate(alts):
        net = p_high * highs[i] + p_low * lows[i] - costs[i]
        if name == best:
            fill, border = "#0e7490", "#22d3ee"
        else:
            fill, border = "#1e1b4b", "#6366f1"
        lines.append(
            f'  A{i} [label="{esc(name)}\\nNet EV = {net:g}", shape=box, fillcolor="{fill}", color="{border}"];'
        )
        lines.append(f'  D -> A{i} [label="cost {costs[i]:g}"];')
        lines.append(
            f'  H{i} [label="High demand\\nreturn {highs[i]:g}", shape=box, fillcolor="#0f172a", color="#38bdf8"];'
        )
        lines.append(
            f'  L{i} [label="Low demand\\nreturn {lows[i]:g}", shape=box, fillcolor="#0f172a", color="#a855f7"];'
        )
        lines.append(f'  A{i} -> H{i} [label="p = {p_high:g}"];')
        lines.append(f'  A{i} -> L{i} [label="p = {p_low:g}"];')
    lines.append("}")
    return "\n".join(lines)


def format_matrix_summary(m_res):
    top_row = m_res["results_df"].sort_values("Rank").iloc[0]
    n_alts = len(m_res["results_df"])
    return (
        f"In the Decision Matrix across {n_alts} alternatives, "
        f"'{top_row['Alternative']}' ranks #1 with a total score of {float(top_row['Total Score']):g}."
    )


def format_tree_summary(t_res, tree_data):
    top_row = t_res["results_df"].sort_values("Rank").iloc[0]
    n_alts = len(t_res["results_df"])
    p_high = tree_data[4] if tree_data else 0.0
    p_low = round(1.0 - p_high, 6)
    exp_ret = float(top_row["Expected Return"])
    net_ev = float(top_row["Net EV"])
    return (
        f"In the Decision Tree across {n_alts} alternatives (high demand p={p_high:g}, low demand p={p_low:g}), "
        f"'{top_row['Alternative']}' achieves the highest Net EV of {net_ev:g} (Expected Return = {exp_ret:g})."
    )


def format_comparison_summary(m_res, t_res, cmp_res):
    m_best = cmp_res["matrix_best"]
    t_best = cmp_res["tree_best"]
    m_score = float(m_res["best_score"])
    t_net_ev = float(t_res["best_net_ev"])
    if cmp_res["agreed"]:
        return (
            f"Both techniques agree on '{m_best}' as the top alternative "
            f"(Decision Matrix score = {m_score:g}, Decision Tree Net EV = {t_net_ev:g})."
        )
    return (
        f"The two techniques point to different top alternatives: Decision Matrix recommends "
        f"'{m_best}' (score = {m_score:g}), while Decision Tree recommends '{t_best}' (Net EV = {t_net_ev:g})."
    )


def matrix_inputs(alts):
    st.caption(
        "Each row is a criterion (e.g. Price, Quality, Time, Risk). Weight = importance. "
        "Type: 'benefit' = higher is better, 'cost' = lower is better (use it for Risk or Cost). "
        "Add or delete rows as you need."
    )
    rows = []
    for crit in D["criteria_weights"]:
        row = {"Criterion": crit, "Type": D["criteria_types"][crit], "Weight": D["criteria_weights"][crit]}
        defaults = D["criteria_scores"][crit]
        for i, a in enumerate(alts):
            row[a] = default_at(defaults, i)
        rows.append(row)
    return st.data_editor(
        pd.DataFrame(rows),
        num_rows="dynamic",
        key="matrix_" + "|".join(alts),
        column_config={
            "Type": st.column_config.SelectboxColumn("Type", options=["benefit", "cost"], required=True),
            "Weight": st.column_config.NumberColumn("Weight", min_value=0.0),
        },
    )


def tree_inputs(alts):
    st.caption("For each alternative: its cost and the expected return if demand is high or low.")

    root_label = DEFAULT_ROOT_LABEL

    name_taken = DO_NOTHING.lower() in {a.lower() for a in alts}
    include_do_nothing = st.checkbox(
        f"Add the '{DO_NOTHING}' option (Decision Tree only)",
        value=True,
        disabled=name_taken,
        help="This option is evaluated in the Decision Tree only. It is not part of the Decision Matrix.",
    )
    add_do_nothing = include_do_nothing and not name_taken
    tree_alts = alts + [DO_NOTHING] if add_do_nothing else list(alts)

    tree_rows = []
    for i, a in enumerate(tree_alts):
        is_extra = add_do_nothing and i == len(alts)
        tree_rows.append(
            {
                "Alternative": a,
                "Cost": 0.0 if is_extra else default_at(D["tree_costs"], i),
                "High Return": 0.0 if is_extra else default_at(D["tree_high_returns"], i),
                "Low Return": 0.0 if is_extra else default_at(D["tree_low_returns"], i),
            }
        )
    tree_df = st.data_editor(
        pd.DataFrame(tree_rows),
        key="tree_" + "|".join(tree_alts),
        disabled=["Alternative"],
        hide_index=True,
    )
    prob_high = st.slider("Probability of high demand", 0.0, 1.0, float(D["prob_high_demand"]), 0.05)
    st.caption(f"Probability of low demand = {1 - prob_high:.2f}")
    return tree_alts, tree_df, prob_high, root_label


# ------------------------------------------------------ A. Problem Definition
with st.container(border=True):
    step_header("A", "Problem Definition", "Who is deciding, what is the problem, and what are the options?")
    c1, c2 = st.columns(2)
    company_name = c1.text_input("Company / Organization", D["company_name"])
    problem_title = c2.text_input("Problem to solve", D["problem_title"])

    n_alts = int(
        st.number_input("Number of alternatives", min_value=2, max_value=8, value=len(DEFAULT_ALTS), step=1)
    )
    name_cols = st.columns(min(n_alts, 4))
    alts = []
    for i in range(n_alts):
        default_name = DEFAULT_ALTS[i] if i < len(DEFAULT_ALTS) else f"Alternative {i + 1}"
        alts.append(name_cols[i % len(name_cols)].text_input(f"Alternative {i + 1}", default_name, key=f"alt_{i}").strip())

if any(a == "" for a in alts):
    st.error("Every alternative needs a name.")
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
    step_header("B", "Data Input", "Enter the data for the technique(s) you selected in Part C. You can change any number and press Calculate again.")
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
                matrix_df = matrix_inputs(alts)
            pos += 1
        if use_tree:
            with tabs[pos]:
                tree_alts, tree_df, prob_high, root_label = tree_inputs(alts)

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
        tree_data = None
        if use_matrix:
            scores, weights, types = build_matrix_inputs(matrix_df, alts)
            matrix_res = calculate_decision_matrix(
                alternatives=alts,
                criteria_scores=scores,
                criteria_weights=weights,
                criteria_types=types,
            )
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
            "company": company_name.strip() or D["company_name"],
            "problem": problem_title.strip() or D["problem_title"],
            "matrix": matrix_res,
            "tree": tree_res,
            "comparison": comparison,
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
                best_card("RECOMMENDED DECISION", m_res["best_alternative"], f"Based on the Decision Matrix · total score {m_res['best_score']:g}"),
                unsafe_allow_html=True,
            )
        elif t_res is not None:
            st.markdown(
                best_card("RECOMMENDED DECISION", t_res["best_alternative"], f"Based on the Decision Tree · Net EV {t_res['best_net_ev']:g}"),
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

        # --- details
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
                st.dataframe(m_res["results_df"], hide_index=True)
                st.bar_chart(m_res["results_df"].set_index("Alternative")["Total Score"])
                st.info(format_matrix_summary(m_res))
            pos += 1

        if t_res is not None:
            with res_tabs[pos]:
                st.dataframe(t_res["results_df"], hide_index=True)
                st.bar_chart(t_res["results_df"].set_index("Alternative")[["Expected Return", "Net EV"]])
                st.markdown("**Decision tree diagram**")
                t_alts, t_costs, t_highs, t_lows, t_p, t_root = state["tree_inputs"]
                st.graphviz_chart(
                    build_tree_dot(t_alts, t_costs, t_highs, t_lows, t_p, t_res["best_alternative"], t_root)
                )
                st.info(format_tree_summary(t_res, state["tree_inputs"]))
            pos += 1

        if cmp_res is not None:
            with res_tabs[pos]:
                st.dataframe(cmp_res["comparison_df"].astype(str), hide_index=True)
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
