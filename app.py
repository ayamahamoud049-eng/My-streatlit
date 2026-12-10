import html

import pandas as pd
import streamlit as st

from DSS2 import (
    DEFAULT_PROBLEM_DATA,
    calculate_decision_matrix,
    calculate_decision_tree,
    compare_techniques,
)

st.set_page_config(
    page_title="Decision Support System",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed",
)

D = DEFAULT_PROBLEM_DATA
DEFAULT_ALTS = list(D["matrix_alternatives"])
DO_NOTHING = "Do Nothing"  # evaluated in the Decision Tree only
DEFAULT_ROOT_LABEL = "Decision"  # fixed text of the root box in the tree diagram
RESERVED_NAMES = {"criterion", "type", "weight"}

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@500;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', 'Cairo', -apple-system, BlinkMacSystemFont, sans-serif;
}

/* Cosmic Midnight Background */
.stApp {
    background:
        radial-gradient(circle at 82% 8%, rgba(139, 92, 246, 0.22) 0%, transparent 38%),
        radial-gradient(circle at 14% 22%, rgba(56, 189, 248, 0.12) 0%, transparent 34%),
        radial-gradient(circle at 50% 95%, rgba(168, 85, 247, 0.14) 0%, transparent 42%),
        linear-gradient(180deg, #06091A 0%, #090D24 55%, #06091A 100%);
    color: #F8FAFC;
}

/* Main page spacing */
.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1180px;
}

/* Hide default Streamlit chrome clutter */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}

/* Hero Banner */
.hero {
    background: linear-gradient(135deg, rgba(24, 28, 66, 0.88) 0%, rgba(15, 20, 48, 0.92) 55%, rgba(28, 22, 68, 0.88) 100%);
    border: 1px solid rgba(139, 92, 246, 0.32);
    border-radius: 20px;
    padding: 2rem 2.2rem;
    margin-bottom: 1.5rem;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.45), 0 0 28px rgba(139, 92, 246, 0.14);
    text-align: center;
}
.hero-pill {
    display: inline-block;
    background: rgba(139, 92, 246, 0.18);
    border: 1px solid rgba(167, 139, 250, 0.35);
    color: #C4B5FD;
    font-size: 0.72rem;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    padding: 0.3rem 0.85rem;
    border-radius: 999px;
    margin-bottom: 0.75rem;
}
.hero h1 {
    margin: 0 0 0.45rem 0;
    font-size: 2.05rem;
    font-weight: 800;
    color: #F8FAFC;
    letter-spacing: -0.02em;
}
.hero p {
    color: #CBD5E1;
    font-size: 1rem;
    margin: 0 auto;
    max-width: 680px;
    line-height: 1.55;
}

/* Section Containers */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(17, 23, 49, 0.78);
    backdrop-filter: blur(12px);
    border: 1px solid rgba(139, 92, 246, 0.24) !important;
    border-radius: 16px !important;
    padding: 1.25rem 1.35rem !important;
    box-shadow: 0 8px 28px rgba(0, 0, 0, 0.38);
    margin-bottom: 1rem;
}

/* Step Header */
.step-header {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    margin-bottom: 0.25rem;
}
.step-badge {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 32px;
    height: 32px;
    background: linear-gradient(135deg, #A855F7, #6366F1);
    color: #FFFFFF;
    border-radius: 10px;
    font-weight: 800;
    font-size: 0.9rem;
    box-shadow: 0 0 14px rgba(139, 92, 246, 0.55);
    flex-shrink: 0;
}
.step-title {
    font-size: 1.22rem;
    font-weight: 700;
    color: #F8FAFC;
    letter-spacing: -0.01em;
}

/* Primary Button */
div.stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #9333EA 0%, #6366F1 55%, #38BDF8 100%);
    color: #FFFFFF;
    border: 1px solid rgba(196, 181, 253, 0.35);
    border-radius: 999px;
    padding: 0.65rem 1.9rem;
    font-weight: 700;
    font-size: 0.98rem;
    box-shadow: 0 0 22px rgba(139, 92, 246, 0.45);
    transition: all 0.2s ease;
}
div.stButton > button[kind="primary"]:hover {
    transform: translateY(-1px);
    box-shadow: 0 0 28px rgba(56, 189, 248, 0.55);
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap: 0.5rem;
    background-color: rgba(10, 14, 34, 0.85);
    border: 1px solid rgba(139, 92, 246, 0.20);
    padding: 0.35rem;
    border-radius: 12px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 9px;
    padding: 0.45rem 1rem;
    font-weight: 600;
    color: #94A3B8;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(135deg, rgba(139, 92, 246, 0.30), rgba(56, 189, 248, 0.18)) !important;
    color: #F8FAFC !important;
    border: 1px solid rgba(167, 139, 250, 0.35);
    box-shadow: 0 0 12px rgba(139, 92, 246, 0.25);
}

/* Recommended Decision Card */
.best-card {
    border-radius: 16px;
    padding: 1.25rem 1.5rem;
    background: linear-gradient(135deg, rgba(139, 92, 246, 0.18), rgba(56, 189, 248, 0.14));
    border: 1px solid rgba(167, 139, 250, 0.38);
    border-left: 5px solid #38BDF8;
    box-shadow: 0 0 24px rgba(139, 92, 246, 0.18);
    margin-bottom: 1rem;
}
.best-card .label {
    font-size: 0.72rem;
    letter-spacing: 0.09em;
    color: #38BDF8;
    font-weight: 700;
    text-transform: uppercase;
}
.best-card .name {
    font-size: 1.65rem;
    font-weight: 800;
    color: #F8FAFC;
    margin: 0.2rem 0 0.25rem 0;
}
.best-card .note {
    color: #CBD5E1;
    font-size: 0.92rem;
}

/* Custom Ranking Bars */
.rank-box {
    background: rgba(11, 16, 38, 0.78);
    border: 1px solid rgba(139, 92, 246, 0.24);
    border-radius: 14px;
    padding: 1rem 1.1rem;
}
.rank-title {
    font-size: 0.95rem;
    font-weight: 700;
    color: #F8FAFC;
    margin-bottom: 0.75rem;
}
.rank-row {
    margin-bottom: 0.7rem;
}
.rank-row:last-child {
    margin-bottom: 0;
}
.rank-meta {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 0.88rem;
    margin-bottom: 0.28rem;
}
.rank-name {
    font-weight: 600;
    color: #E2E8F0;
}
.rank-badge {
    display: inline-block;
    font-size: 0.75rem;
    font-weight: 700;
    padding: 1px 7px;
    border-radius: 6px;
    margin-right: 6px;
    background: rgba(139, 92, 246, 0.22);
    color: #C4B5FD;
}
.rank-badge.top {
    background: rgba(56, 189, 248, 0.22);
    color: #38BDF8;
    border: 1px solid rgba(56, 189, 248, 0.40);
}
.rank-score {
    font-weight: 700;
    color: #38BDF8;
}
.rank-track {
    width: 100%;
    height: 8px;
    background: rgba(30, 41, 59, 0.9);
    border-radius: 999px;
    overflow: hidden;
}
.rank-fill {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, #A855F7, #6366F1);
}
.rank-fill.top {
    background: linear-gradient(90deg, #E879F9, #8B5CF6, #38BDF8);
}
</style>

<div class="hero">
  <div class="hero-pill">Decision Support System</div>
  <h1>🎯 Make the Best Decision in Minutes</h1>
  <p>Define the problem, enter your criteria or financial estimates, apply your preferred decision technique(s), and compare results clearly.</p>
</div>
""",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------- helpers
def default_at(values, i):
    return values[i] if i < len(values) else 0.0


def step_header(letter, title, subtitle=""):
    st.markdown(
        f'<div class="step-header"><span class="step-badge">{html.escape(letter)}</span>'
        f'<span class="step-title">{html.escape(title)}</span></div>',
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


def build_matrix_inputs(df, alternatives):
    scores, weights, types = {}, {}, {}
    for _, row in df.iterrows():
        name = "" if pd.isna(row["Criterion"]) else str(row["Criterion"]).strip()
        if not name:
            continue
        if name in scores:
            raise ValueError(f"اسم الخاصية '{name}' مكرر.")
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
    values = df[score_col].astype(float)
    lo, hi = values.min(), values.max()
    rows_html = []
    for _, row in df.iterrows():
        rank_num = int(row["Rank"])
        s = float(row[score_col])
        pct = 100.0 if hi == lo else min(100.0, 8.0 + 92.0 * (s - lo) / (hi - lo))
        top_cls = " top" if rank_num == 1 else ""
        rows_html.append(
            f'<div class="rank-row">'
            f'<div class="rank-meta">'
            f'<span class="rank-name"><span class="rank-badge{top_cls}">#{rank_num}</span>{html.escape(str(row["Alternative"]))}</span>'
            f'<span class="rank-score">{s:g}</span>'
            f'</div>'
            f'<div class="rank-track"><div class="rank-fill{top_cls}" style="width:{pct:.1f}%"></div></div>'
            f'</div>'
        )
    st.markdown(
        f'<div class="rank-box"><div class="rank-title">{html.escape(title)}</div>{"".join(rows_html)}</div>',
        unsafe_allow_html=True,
    )


def esc(text):
    return str(text).replace('"', "'").replace("\\", "/")


def build_tree_dot(alts, costs, highs, lows, p_high, best, root_label):
    p_low = round(1.0 - p_high, 6)
    lines = [
        "digraph G {",
        '  graph [rankdir=LR, bgcolor="transparent", nodesep=0.4, ranksep=1.05];',
        '  node [fontname="Helvetica", fontsize=11, style="filled,rounded", fontcolor="#F8FAFC", color="#6366F1"];',
        '  edge [fontname="Helvetica", fontsize=10, fontcolor="#CBD5E1", color="#64748B"];',
        f'  D [label="{esc(root_label)}", shape=box, style="filled,rounded", fillcolor="#2E1065", color="#A855F7", penwidth=1.8];',
    ]
    for i, name in enumerate(alts):
        net = p_high * highs[i] + p_low * lows[i] - costs[i]
        is_best = name == best
        fill = "#0C2D48" if is_best else "#171D42"
        border = "#38BDF8" if is_best else "#8B5CF6"
        pen = "2.2" if is_best else "1.3"
        lines.append(
            f'  A{i} [label="{esc(name)}\\nNet EV = {net:g}", shape=ellipse, style="filled", '
            f'fillcolor="{fill}", color="{border}", penwidth={pen}];'
        )
        lines.append(f'  D -> A{i} [label="cost {costs[i]:g}"];')
        lines.append(
            f'  H{i} [label="High demand\\nreturn {highs[i]:g}", shape=box, style="filled,rounded", '
            f'fillcolor="#111731", color="#475569"];'
        )
        lines.append(
            f'  L{i} [label="Low demand\\nreturn {lows[i]:g}", shape=box, style="filled,rounded", '
            f'fillcolor="#111731", color="#475569"];'
        )
        lines.append(f'  A{i} -> H{i} [label="p = {p_high:g}"];')
        lines.append(f'  A{i} -> L{i} [label="p = {p_low:g}"];')
    lines.append("}")
    return "\n".join(lines)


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
        use_container_width=True,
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
        use_container_width=True,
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
    use_matrix = t1.checkbox("Decision Matrix", value=True)
    t1.caption(
        "Scores each alternative against weighted criteria (benefit / cost) "
        "and ranks them by total weighted score."
    )
    use_tree = t2.checkbox("Decision Tree", value=True)
    t2.caption(
        "Uses probabilities, costs and returns to compute the Expected Return "
        "and Net EV (expected return − cost) of each alternative."
    )
    if not (use_matrix or use_tree):
        st.warning("Select at least one technique.")
    calculate = st.button("Calculate Results", type="primary", disabled=not (use_matrix or use_tree))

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
            st.warning("You changed the inputs or the techniques. Press Calculate Results to refresh.")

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

        st.write("")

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
                st.dataframe(m_res["results_df"], hide_index=True, use_container_width=True)
                st.bar_chart(m_res["results_df"].set_index("Alternative")["Total Score"], color="#8B5CF6")
                st.info(m_res["explanation"])
            pos += 1

        if t_res is not None:
            with res_tabs[pos]:
                st.dataframe(t_res["results_df"], hide_index=True, use_container_width=True)
                st.bar_chart(
                    t_res["results_df"].set_index("Alternative")[["Expected Return", "Net EV"]],
                    color=["#A855F7", "#38BDF8"],
                )
                st.markdown("**Decision tree diagram**")
                t_alts, t_costs, t_highs, t_lows, t_p, t_root = state["tree_inputs"]
                st.graphviz_chart(
                    build_tree_dot(t_alts, t_costs, t_highs, t_lows, t_p, t_res["best_alternative"], t_root)
                )
                st.info(t_res["explanation"])
            pos += 1

        if cmp_res is not None:
            with res_tabs[pos]:
                st.dataframe(cmp_res["comparison_df"].astype(str), hide_index=True, use_container_width=True)
                matrix_names = set(m_res["results_df"]["Alternative"])
                only_tree = [a for a in state["tree_inputs"][0] if a not in matrix_names]
                if only_tree:
                    st.caption(
                        f"{', '.join(only_tree)}: evaluated in the Decision Tree only, "
                        "so it has no Decision Matrix rank."
                    )
                if cmp_res["agreed"]:
                    st.success(cmp_res["comparison_explanation"])
                else:
                    st.warning(cmp_res["comparison_explanation"])
                    st.caption(
                        "الاختلاف طبيعي: الـ Decision Matrix بتعتمد على أوزان ودرجات المعايير، "
                        "أما الـ Decision Tree فبتعتمد على الاحتمالات والعوائد والتكلفة (القيمة المتوقعة)."
                    )
