import html

import pandas as pd
import streamlit as st

from DSS2 import DEFAULT_PROBLEM_DATA, run_dss_engine

st.set_page_config(page_title="Decision Support System", page_icon="🎯", layout="wide")

D = DEFAULT_PROBLEM_DATA
DEFAULT_ALTS = list(D["matrix_alternatives"])
DO_NOTHING = "Do Nothing"  # evaluated in the Decision Tree only
RESERVED_NAMES = {"criterion", "type", "weight"}


def default_at(values, i):
    return values[i] if i < len(values) else 0.0

st.markdown(
    """
<style>
.hero {text-align:center; padding:1.2rem 0 0.4rem;}
.hero h1 {margin-bottom:0.2rem;}
.hero p {opacity:.7; margin:0;}
.step-badge {display:inline-block; background:#6C5CE7; color:#fff; border-radius:8px;
             padding:2px 11px; font-weight:700; margin-right:10px;}
.step-title {font-size:1.25rem; font-weight:700;}
.best-card {border-radius:16px; padding:1.1rem 1.4rem;
            background:linear-gradient(135deg, rgba(108,92,231,.20), rgba(0,184,148,.20));
            border:1px solid rgba(108,92,231,.40); margin-bottom:.6rem;}
.best-card .label {font-size:.72rem; letter-spacing:.08em; opacity:.75; font-weight:600;}
.best-card .name {font-size:1.7rem; font-weight:800; margin:.15rem 0;}
.best-card .note {opacity:.8;}
</style>
<div class="hero">
  <h1>🎯 Make the Best Decision in Minutes</h1>
  <p>Define the problem, enter your data, apply two decision techniques, and compare the results.</p>
</div>
""",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------- helpers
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
    st.markdown(f"**{title}**")
    values = df[score_col].astype(float)
    lo, hi = values.min(), values.max()
    for _, row in df.iterrows():
        s = float(row[score_col])
        frac = 1.0 if hi == lo else min(1.0, 0.05 + 0.95 * (s - lo) / (hi - lo))
        st.progress(frac, text=f"#{int(row['Rank'])}  {row['Alternative']}  —  {s:g}")


def esc(text):
    return str(text).replace('"', "'").replace("\\", "/")


def build_tree_dot(alts, costs, highs, lows, p_high, best):
    p_low = round(1.0 - p_high, 6)
    lines = [
        "digraph G {",
        '  graph [rankdir=LR, bgcolor="white", nodesep=0.35, ranksep=1.0];',
        '  node [fontname="Helvetica", fontsize=11, style=filled, fontcolor="black", color="#555555"];',
        '  edge [fontname="Helvetica", fontsize=10, fontcolor="black", color="#555555"];',
        '  D [label="Decision", shape=square, fillcolor="#FFE08A"];',
    ]
    for i, name in enumerate(alts):
        net = p_high * highs[i] + p_low * lows[i] - costs[i]
        fill = "#B7F0C1" if name == best else "#DCD6FF"
        lines.append(f'  A{i} [label="{esc(name)}\\nNet EV = {net:g}", shape=ellipse, fillcolor="{fill}"];')
        lines.append(f'  D -> A{i} [label="cost {costs[i]:g}"];')
        lines.append(f'  H{i} [label="High demand\\nreturn {highs[i]:g}", shape=box, fillcolor="#FFFFFF"];')
        lines.append(f'  L{i} [label="Low demand\\nreturn {lows[i]:g}", shape=box, fillcolor="#FFFFFF"];')
        lines.append(f'  A{i} -> H{i} [label="p = {p_high:g}"];')
        lines.append(f'  A{i} -> L{i} [label="p = {p_low:g}"];')
    lines.append("}")
    return "\n".join(lines)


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

sig_key = "|".join(alts)

# ------------------------------------------------------------ B. Data Input
with st.container(border=True):
    step_header("B", "Data Input", "Enter the data of the problem. You can change any number and press Calculate again.")
    tab_m, tab_t = st.tabs(["Criteria & scores (Decision Matrix)", "Costs, returns & probability (Decision Tree)"])

    with tab_m:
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
                row[a] = defaults[i] if i < len(defaults) else 0.0
            rows.append(row)
        matrix_df = st.data_editor(
            pd.DataFrame(rows),
            num_rows="dynamic",
            key="matrix_" + sig_key,
            column_config={
                "Type": st.column_config.SelectboxColumn("Type", options=["benefit", "cost"], required=True),
                "Weight": st.column_config.NumberColumn("Weight", min_value=0.0),
            },
        )

    with tab_t:
        st.caption("For each alternative: its cost and the expected return if demand is high or low.")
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

# --------------------------------------------------- C. Apply Decision Techniques
with st.container(border=True):
    step_header("C", "Apply Decision Techniques", "Both techniques are applied on the same problem and the same alternatives.")
    t1, t2 = st.columns(2)
    t1.markdown(
        "**1. Decision Matrix**  \nScores each alternative against weighted criteria "
        "(benefit / cost) and ranks them by total weighted score."
    )
    t2.markdown(
        "**2. Decision Tree**  \nUses probabilities, costs and returns to compute the Expected Return "
        "and Net EV (expected return − cost) of each alternative."
    )
    calculate = st.button("Calculate", type="primary")

current_sig = repr((company_name, problem_title, alts, tree_alts, matrix_df.to_dict("records"), tree_df.to_dict("records"), prob_high))

if calculate:
    try:
        scores, weights, types = build_matrix_inputs(matrix_df, alts)
        costs, highs, lows = build_tree_inputs(tree_df)
        result = run_dss_engine(
            matrix_alternatives=alts,
            criteria_scores=scores,
            criteria_weights=weights,
            criteria_types=types,
            tree_alternatives=tree_alts,
            tree_costs=costs,
            tree_high_returns=highs,
            tree_low_returns=lows,
            prob_high_demand=prob_high,
            company_name=company_name,
            problem_title=problem_title,
        )
    except ValueError as err:
        st.error(str(err))
    else:
        st.session_state["dss"] = {
            "result": result,
            "sig": current_sig,
            "tree": (list(tree_alts), costs, highs, lows, prob_high),
        }

# ------------------------------------------------ D. Results & Recommendation
state = st.session_state.get("dss")
if state:
    res = state["result"]
    matrix_res = res["decision_matrix"]
    tree_res = res["decision_tree"]
    cmp_res = res["comparison"]

    with st.container(border=True):
        step_header("D", "Results & Recommendation")
        if state["sig"] != current_sig:
            st.warning("You changed the inputs. Press Calculate to refresh the results.")

        st.markdown(f"### {res['company_name']}")
        st.caption(res["problem_title"])

        if cmp_res["agreed"]:
            st.markdown(
                best_card("RECOMMENDED DECISION", cmp_res["matrix_best"], "Both techniques agree on this alternative."),
                unsafe_allow_html=True,
            )
        else:
            b1, b2 = st.columns(2)
            b1.markdown(
                best_card("DECISION MATRIX SUGGESTS", cmp_res["matrix_best"], f"Total score {matrix_res['best_score']:g}"),
                unsafe_allow_html=True,
            )
            b2.markdown(
                best_card("DECISION TREE SUGGESTS", cmp_res["tree_best"], f"Net EV {tree_res['best_net_ev']:g}"),
                unsafe_allow_html=True,
            )

        st.markdown("#### Ranking of alternatives")
        r1, r2 = st.columns(2)
        with r1:
            render_ranking(matrix_res["results_df"], "Total Score", "Decision Matrix")
        with r2:
            render_ranking(tree_res["results_df"], "Net EV", "Decision Tree")

        tab1, tab2, tab3 = st.tabs(["Decision Matrix", "Decision Tree", "Comparison"])

        with tab1:
            st.dataframe(matrix_res["results_df"], hide_index=True)
            st.bar_chart(matrix_res["results_df"].set_index("Alternative")["Total Score"])
            st.info(matrix_res["explanation"])

        with tab2:
            st.dataframe(tree_res["results_df"], hide_index=True)
            st.bar_chart(tree_res["results_df"].set_index("Alternative")[["Expected Return", "Net EV"]])
            st.markdown("**Decision tree diagram**")
            t_alts, t_costs, t_highs, t_lows, t_p = state["tree"]
            st.graphviz_chart(build_tree_dot(t_alts, t_costs, t_highs, t_lows, t_p, tree_res["best_alternative"]))
            st.info(tree_res["explanation"])

        with tab3:
            st.dataframe(cmp_res["comparison_df"].astype(str), hide_index=True)
            matrix_names = set(matrix_res["results_df"]["Alternative"])
            only_tree = [a for a in state["tree"][0] if a not in matrix_names]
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
