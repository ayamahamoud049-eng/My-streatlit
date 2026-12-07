import pandas as pd
import streamlit as st

from DSS2 import DEFAULT_PROBLEM_DATA, run_dss_engine

st.set_page_config(page_title="Decision Support System", page_icon="🏥", layout="wide")

D = DEFAULT_PROBLEM_DATA

st.title("Decision Support System")

# ---------------------------------------------------------------- general info
c1, c2 = st.columns(2)
company_name = c1.text_input("Company name", D["company_name"])
problem_title = c2.text_input("Problem title", D["problem_title"])

tab_matrix, tab_tree = st.tabs(["Decision Matrix", "Decision Tree"])

# ------------------------------------------------------------- decision matrix
with tab_matrix:
    alts_text = st.text_input(
        "Alternatives (comma separated)", ", ".join(D["matrix_alternatives"])
    )
    alts = [a.strip() for a in alts_text.split(",") if a.strip()]

    if not alts:
        st.error("Enter at least one alternative.")
        st.stop()
    if len({a.lower() for a in alts}) != len(alts):
        st.error("Alternative names must not be duplicated.")
        st.stop()

    crits = list(D["criteria_weights"].keys())
    default_alts = D["matrix_alternatives"]
    rows = []
    for c in crits:
        row = {
            "Criterion": c,
            "Type": D["criteria_types"][c],
            "Weight": D["criteria_weights"][c],
        }
        for i, a in enumerate(alts):
            if a in default_alts:
                row[a] = D["criteria_scores"][c][default_alts.index(a)]
            else:
                row[a] = 0.0
        rows.append(row)

    st.caption("Edit the table below. Use type 'cost' when a lower value is better.")
    matrix_df = st.data_editor(
        pd.DataFrame(rows),
        num_rows="dynamic",
        key="matrix_editor_" + "|".join(alts),
        column_config={
            "Type": st.column_config.SelectboxColumn(
                "Type", options=["benefit", "cost"], required=True
            ),
        },
    )

# --------------------------------------------------------------- decision tree
with tab_tree:
    st.caption("Edit the table below. Returns are for high and low demand scenarios.")
    tree_df = st.data_editor(
        pd.DataFrame(
            {
                "Alternative": D["tree_alternatives"],
                "Cost": D["tree_costs"],
                "High Return": D["tree_high_returns"],
                "Low Return": D["tree_low_returns"],
            }
        ),
        num_rows="dynamic",
        key="tree_editor",
    )
    prob_high = st.slider("Probability of high demand", 0.0, 1.0, D["prob_high_demand"], 0.05)


# --------------------------------------------------------------------- helpers
def build_matrix_inputs(df, alternatives):
    df = df.copy()
    df["Criterion"] = df["Criterion"].fillna("").astype(str).str.strip()
    df = df[df["Criterion"] != ""]
    scores, weights, types = {}, {}, {}
    for _, row in df.iterrows():
        name = row["Criterion"]
        types[name] = row["Type"] if pd.notna(row["Type"]) else "benefit"
        weights[name] = float(row["Weight"]) if pd.notna(row["Weight"]) else 0.0
        scores[name] = [float(row[a]) if pd.notna(row[a]) else 0.0 for a in alternatives]
    return scores, weights, types


def build_tree_inputs(df):
    df = df.copy()
    df["Alternative"] = df["Alternative"].fillna("").astype(str).str.strip()
    df = df[df["Alternative"] != ""]
    df = df.fillna(0.0)
    return (
        df["Alternative"].tolist(),
        df["Cost"].astype(float).tolist(),
        df["High Return"].astype(float).tolist(),
        df["Low Return"].astype(float).tolist(),
    )


# ----------------------------------------------------------------------- run
st.divider()

scores, weights, types = build_matrix_inputs(matrix_df, alts)
t_alts, t_costs, t_high, t_low = build_tree_inputs(tree_df)

try:
    result = run_dss_engine(
        matrix_alternatives=alts,
        criteria_scores=scores,
        criteria_weights=weights,
        criteria_types=types,
        tree_alternatives=t_alts,
        tree_costs=t_costs,
        tree_high_returns=t_high,
        tree_low_returns=t_low,
        prob_high_demand=prob_high,
        company_name=company_name,
        problem_title=problem_title,
    )
except ValueError as err:
    st.error(str(err))
    st.stop()

st.header(result["company_name"])
st.subheader(result["problem_title"])

matrix_res = result["decision_matrix"]
tree_res = result["decision_tree"]
comparison = result["comparison"]

m1, m2 = st.columns(2)
m1.metric("Best by Decision Matrix", matrix_res["best_alternative"])
m2.metric("Best by Decision Tree", tree_res["best_alternative"])

st.markdown("### Decision Matrix")
st.dataframe(matrix_res["results_df"], hide_index=True)
st.info(matrix_res["explanation"])

st.markdown("### Decision Tree")
st.dataframe(tree_res["results_df"], hide_index=True)
st.info(tree_res["explanation"])

st.markdown("### Comparison")
st.dataframe(comparison["comparison_df"], hide_index=True)
if comparison["agreed"]:
    st.success(comparison["comparison_explanation"])
else:
    st.warning(comparison["comparison_explanation"])
