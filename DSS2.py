         import pandas as pd


DEFAULT_PROBLEM_DATA = {
    "company_name": "General Hospital",
    "problem_title": "Optimal Utilization of Newly Acquired Medical Equipment",
    "matrix_alternatives": ["New Branch", "Distribute", "Replace"],
    # نوع كل خاصية: "benefit" (الأعلى أفضل) أو "cost" (الأقل أفضل)
    "criteria_types": {
        "Price": "benefit",
        "Patient Comfort": "benefit",
        "Time": "benefit",
    },
    "criteria_weights": {
        "Price": 5.0,
        "Patient Comfort": 3.0,
        "Time": 2.0,
    },
    "criteria_scores": {
        "Price": [1.0, 5.0, 2.0],
        "Patient Comfort": [4.5, 4.0, 3.5],
        "Time": [1.5, 5.0, 2.5],
    },
    "tree_alternatives": ["New Branch", "Distribute", "Replacing", "Do Nothing"],
    "tree_costs": [10.0, 4.0, 2.0, 0.0],
    "tree_high_returns": [22.0, 9.0, 6.0, 0.0],
    "tree_low_returns": [7.0, 5.0, 3.5, 0.0],
    "prob_high_demand": 0.6,
}


def _clean_alternatives(alternatives: list[str]) -> list[str]:
    """ينظف أسماء البدائل ويتأكد من عدم وجود بديل فارغ أو مكرر."""
    cleaned = [str(alt).strip() for alt in alternatives if str(alt).strip()]
    if not cleaned:
        raise ValueError("يجب إدخال اسم بديل واحد على الأقل.")
    if len(set(name.lower() for name in cleaned)) != len(cleaned):
        raise ValueError("أسماء البدائل يجب ألا تكون مكررة.")
    return cleaned


def _normalize_criterion_type(raw_type: str) -> str:
    val = str(raw_type).strip().lower()
    if val in ("benefit", "max", "profit", "منفعة", "ربح"):
        return "benefit"
    if val in ("cost", "min", "risk", "تكلفة", "مخاطرة"):
        return "cost"
    raise ValueError(f"نوع الخاصية '{raw_type}' غير صحيح. استخدم 'benefit' أو 'cost'.")


def _clean_criteria(
    criteria_scores: dict[str, list[float]],
    criteria_weights: dict[str, float],
    expected_len: int,
    criteria_types: dict[str, str] | None = None,
) -> tuple[dict[str, float], dict[str, list[float]], dict[str, str]]:
    """ينظف الخصائص وأوزانها ودرجاتها ونوعها (benefit أو cost)."""
    cleaned_weights: dict[str, float] = {}
    cleaned_scores: dict[str, list[float]] = {}
    cleaned_types: dict[str, str] = {}
    raw_types = criteria_types or {}

    for raw_crit, raw_weight in criteria_weights.items():
        crit = str(raw_crit).strip()
        if not crit:
            continue
        if crit in cleaned_weights:
            raise ValueError(f"اسم الخاصية/المعيار '{crit}' مكرر.")

        weight = float(raw_weight)
        if weight < 0:
            raise ValueError(f"وزن الخاصية '{crit}' لا يمكن أن يكون سالباً.")

        if raw_crit not in criteria_scores:
            raise ValueError(f"درجات الخاصية '{crit}' غير موجودة.")

        scores_list = criteria_scores[raw_crit]
        if len(scores_list) != expected_len:
            raise ValueError(
                f"عدد درجات الخاصية '{crit}' ({len(scores_list)}) لا يطابق عدد البدائل ({expected_len})."
            )

        ctype_raw = raw_types.get(raw_crit, raw_types.get(crit, "benefit"))
        ctype = _normalize_criterion_type(ctype_raw)

        cleaned_weights[crit] = weight
        cleaned_scores[crit] = [float(s) for s in scores_list]
        cleaned_types[crit] = ctype

    if not cleaned_weights:
        raise ValueError("يجب إدخال خاصية/معيار واحد على الأقل بوزن صحيح.")

    return cleaned_weights, cleaned_scores, cleaned_types


def calculate_decision_matrix(
    alternatives: list[str],
    criteria_scores: dict[str, list[float]],
    criteria_weights: dict[str, float],
    criteria_types: dict[str, str] | None = None,
) -> dict:
    """
    يحسب درجات البدائل لأي عدد من البدائل والخصائص ويرتبها تنازلياً.
    بالنسبة لخاصية 'cost'، يتم تحويل القيمة إلى سالبة (-val) قبل الضرب في الوزن
    حتى تكون القيمة الأقل هي الأفضل تلقائياً.
    """
    alts = _clean_alternatives(alternatives)
    weights, scores, types = _clean_criteria(
        criteria_scores=criteria_scores,
        criteria_weights=criteria_weights,
        expected_len=len(alts),
        criteria_types=criteria_types,
    )
    total_weight = sum(weights.values())

    rows = []
    for idx, alt in enumerate(alts):
        weighted_cols = {}
        total_score = 0.0

        for crit, weight in weights.items():
            raw_val = scores[crit][idx]
            effective_val = -raw_val if types[crit] == "cost" else raw_val
            weighted_val = effective_val * weight
            tag = "Cost" if types[crit] == "cost" else "Benefit"
            weighted_cols[f"{crit} [{tag}, w={weight:g}]"] = round(weighted_val, 4)
            total_score += weighted_val

        row = {
            "Alternative": alt,
            "Total Score": round(total_score, 4),
        }
        if total_weight > 0:
            row["Weighted Average"] = round(total_score / total_weight, 4)
        row.update(weighted_cols)
        rows.append(row)

    df = (
        pd.DataFrame(rows)
        .sort_values(by=["Total Score", "Alternative"], ascending=[False, True])
        .reset_index(drop=True)
    )
    df.insert(0, "Rank", df.index + 1)

    best_alt = df.iloc[0]["Alternative"]
    best_score = df.iloc[0]["Total Score"]

    explanation = (
        f"بناءً على {len(weights)} خصائص و{len(alts)} بدائل في Decision Matrix، "
        f"يأتي البديل '{best_alt}' في المركز الأول بمجموع {best_score:g}."
    )

    return {
        "results_df": df,
        "best_alternative": best_alt,
        "best_score": best_score,
        "total_weight": round(total_weight, 4),
        "criteria_types": types,
        "explanation": explanation,
    }


def calculate_decision_tree(
    alternatives: list[str],
    costs: list[float],
    high_demand_returns: list[float],
    low_demand_returns: list[float],
    prob_high_demand: float = 0.6,
) -> dict:
    """
    يحسب Expected Return و Net EV لأي عدد من البدائل في Decision Tree ويرتبها حسب Net EV.
    """
    alts = _clean_alternatives(alternatives)
    n_alts = len(alts)

    if not (len(costs) == len(high_demand_returns) == len(low_demand_returns) == n_alts):
        raise ValueError("يجب أن يتساوى عدد التكاليف والعوائد العليا والدنيا مع عدد البدائل.")

    p_high = float(prob_high_demand)
    if not (0.0 <= p_high <= 1.0):
        raise ValueError("احتمال السيناريو الأول يجب أن يكون بين 0 و 1.")
    p_low = round(1.0 - p_high, 6)

    rows = []
    for i, alt in enumerate(alts):
        cost = float(costs[i])
        r_high = float(high_demand_returns[i])
        r_low = float(low_demand_returns[i])

        expected_return = (p_high * r_high) + (p_low * r_low)
        net_ev = expected_return - cost

        rows.append({
            "Alternative": alt,
            "Cost": round(cost, 4),
            f"High Return ({p_high:g})": round(r_high, 4),
            f"Low Return ({p_low:g})": round(r_low, 4),
            "Expected Return": round(expected_return, 4),
            "Net EV": round(net_ev, 4),
        })

    df = (
        pd.DataFrame(rows)
        .sort_values(by=["Net EV", "Alternative"], ascending=[False, True])
        .reset_index(drop=True)
    )
    df.insert(0, "Rank", df.index + 1)

    best_alt = df.iloc[0]["Alternative"]
    best_net_ev = df.iloc[0]["Net EV"]
    best_ev = df.iloc[0]["Expected Return"]

    explanation = (
        f"بناءً على {len(alts)} بدائل في Decision Tree (احتمال={p_high:g} والمكمل={p_low:g})، "
        f"يحقق البديل '{best_alt}' أعلى Net EV بقيمة {best_net_ev:g} (بعائد متوقع {best_ev:g})."
    )

    return {
        "results_df": df,
        "prob_high": p_high,
        "prob_low": p_low,
        "best_alternative": best_alt,
        "best_expected_return": best_ev,
        "best_net_ev": best_net_ev,
        "explanation": explanation,
    }


def compare_techniques(matrix_res: dict, tree_res: dict) -> dict:
    """يقارن بين نتائج الطريقتين لأي بدائل أدخلها المستخدم."""
    m_best = matrix_res["best_alternative"]
    t_best = tree_res["best_alternative"]
    agreed = m_best == t_best

    m_df = matrix_res["results_df"].set_index("Alternative")
    t_df = tree_res["results_df"].set_index("Alternative")
    all_alts = list(dict.fromkeys(list(m_df.index) + list(t_df.index)))

    rows = []
    for alt in all_alts:
        rows.append({
            "Alternative": alt,
            "Matrix Rank": int(m_df.loc[alt, "Rank"]) if alt in m_df.index else "-",
            "Matrix Score": float(m_df.loc[alt, "Total Score"]) if alt in m_df.index else "-",
            "Tree Rank": int(t_df.loc[alt, "Rank"]) if alt in t_df.index else "-",
            "Tree Net EV": float(t_df.loc[alt, "Net EV"]) if alt in t_df.index else "-",
        })

    comparison_df = pd.DataFrame(rows)

    if agreed:
        explanation = (
            f"النتيجة متطابقة: كلتا الطريقتين اختارتا البديل '{m_best}' كأفضل خيار "
            f"بناءً على البيانات المدخلة."
        )
    else:
        explanation = (
            f"النتيجة مختلفة: Decision Matrix رشّحت '{m_best}' ({matrix_res['best_score']:g}) "
            f"حسب أوزان الخصائص والدرجات، بينما Decision Tree رشّحت '{t_best}' "
            f"(Net EV = {tree_res['best_net_ev']:g}) حسب الاحتمالات والعوائد والتكلفة."
        )

    return {
        "agreed": agreed,
        "matrix_best": m_best,
        "tree_best": t_best,
        "comparison_df": comparison_df,
        "comparison_explanation": explanation,
    }


def run_dss_engine(
    matrix_alternatives: list[str],
    criteria_scores: dict[str, list[float]],
    criteria_weights: dict[str, float],
    tree_alternatives: list[str],
    tree_costs: list[float],
    tree_high_returns: list[float],
    tree_low_returns: list[float],
    prob_high_demand: float = 0.6,
    criteria_types: dict[str, str] | None = None,
    company_name: str = DEFAULT_PROBLEM_DATA["company_name"],
    problem_title: str = DEFAULT_PROBLEM_DATA["problem_title"],
) -> dict:
    """نقطة التشغيل الرئيسية التي تستدعيها واجهة المستخدم."""
    clean_company = str(company_name).strip() or DEFAULT_PROBLEM_DATA["company_name"]
    clean_problem = str(problem_title).strip() or DEFAULT_PROBLEM_DATA["problem_title"]

    matrix_res = calculate_decision_matrix(
        alternatives=matrix_alternatives,
        criteria_scores=criteria_scores,
        criteria_weights=criteria_weights,
        criteria_types=criteria_types,
    )
    tree_res = calculate_decision_tree(
        alternatives=tree_alternatives,
        costs=tree_costs,
        high_demand_returns=tree_high_returns,
        low_demand_returns=tree_low_returns,
        prob_high_demand=prob_high_demand,
    )
    comparison_res = compare_techniques(matrix_res, tree_res)

    return {
        "company_name": clean_company,
        "problem_title": clean_problem,
        "decision_matrix": matrix_res,
        "decision_tree": tree_res,
        "comparison": comparison_res,
    }
