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

# ---------------------------------------------------------------- translations
LANG_OPTIONS = ["en", "ar", "es", "fr", "zh"]
LANG_LABELS = {
    "en": "English  |  EN",
    "ar": "العربية  |  AR",
    "es": "Español  |  ES",
    "fr": "Français  |  FR",
    "zh": "中文  |  ZH",
}

TRANSLATIONS = {
    "en": {
        "language_label": "Language",
        "light_mode": "☀️ Light Mode",
        "dark_mode": "🌙 Dark Mode",
        "hero_title": "🎯 Make the Best Decision in Minutes",
        "hero_subtitle": "Define the problem, enter your data, apply the decision technique(s) you choose, and compare the results.",
        "step_a_title": "Problem Definition",
        "step_a_sub": "Who is deciding, what is the problem, and what are the options?",
        "clear_btn": "🗑️ Clear",
        "default_btn": "📥 Default",
        "company_label": "Company / Organization",
        "company_ph": "Enter company or organization name",
        "problem_label": "Problem to solve",
        "problem_ph": "Enter the decision problem",
        "n_alts_label": "Number of alternatives",
        "alt_label": "Alternative {i}",
        "alt_ph": "Enter Alternative {i} name",
        "err_empty_alts": "Enter a name for every alternative (or click 'Default' to load sample data).",
        "err_dup_alts": "Alternative names must not be duplicated.",
        "err_reserved_alts": "Alternative names cannot be 'Criterion', 'Type' or 'Weight'.",
        "step_c_title": "Apply Decision Techniques",
        "step_c_sub": "Choose how to solve the problem: Decision Matrix, Decision Tree, or both (to compare them).",
        "matrix_name": "Decision Matrix",
        "matrix_desc": "Scores each alternative against weighted criteria (benefit / cost) and ranks them by total weighted score.",
        "matrix_pill": "Criteria-Based Scoring",
        "tree_name": "Decision Tree",
        "tree_desc": "Uses probabilities, costs and returns to compute the Expected Return and Net EV (expected return − cost) of each alternative.",
        "tree_pill": "Probability & EV Analysis",
        "warn_no_tech": "Select at least one technique.",
        "calculate_btn": "Calculate",
        "step_b_title": "Data Input",
        "step_b_sub": "Enter the data for the technique(s) you selected in Part C. You can change any number and press Calculate again.",
        "tab_matrix_input": "Criteria & scores (Decision Matrix)",
        "tab_tree_input": "Costs, returns & probability (Decision Tree)",
        "info_tick_tech": "Tick at least one technique in Part C to enter its data.",
        "matrix_caption": "Each row is a criterion (e.g. Price, Quality, Time, Risk). Weight = importance. Type: 'benefit' = higher is better, 'cost' = lower is better (use it for Risk or Cost). Use the buttons below the table to add or remove criteria anytime.",
        "add_crit_btn": "➕ Add Criterion",
        "remove_crit_btn": "🗑️ Remove Criterion",
        "remove_crit_sel": "Select criterion to remove",
        "row_label": "Row {idx}: {name}",
        "unnamed_crit": "(Unnamed criterion)",
        "tree_caption": "For each alternative: its cost and the expected return if demand is high or low.",
        "add_do_nothing": "Add the '{name}' option (Decision Tree only)",
        "do_nothing_help": "This option is evaluated in the Decision Tree only. It is not part of the Decision Matrix.",
        "prob_high_label": "Probability of high demand",
        "prob_low_caption": "Probability of low demand = {p_low:.2f}",
        "step_d_title": "Results & Recommendation",
        "warn_stale_inputs": "You changed the inputs or the techniques. Press Calculate to refresh the results.",
        "default_org": "Organization",
        "default_prob_title": "Decision Problem",
        "rec_label": "RECOMMENDED DECISION",
        "rec_both_agree": "Both techniques agree on this alternative.",
        "rec_matrix_suggests": "DECISION MATRIX SUGGESTS",
        "rec_tree_suggests": "DECISION TREE SUGGESTS",
        "rec_score_note": "Total score {score}",
        "rec_ev_note": "Net EV {ev}",
        "rec_matrix_note": "Based on the Decision Matrix · total score {score}",
        "rec_tree_note": "Based on the Decision Tree · Net EV {ev}",
        "ranking_header": "Ranking of alternatives",
        "tab_comparison": "Comparison",
        "matrix_formula_cap": "Step-by-step formula: Total Score = Σ [ Effective Score × Weight ] (benefit: +score; cost: −score).",
        "tree_formula_cap": "Step-by-step formulas: Expected Return = (P_high × High Return) + (P_low × Low Return)  |  Net EV = Expected Return − Cost.",
        "tree_diagram_header": "Decision tree diagram",
        "only_tree_cap": "{alts}: evaluated in the Decision Tree only, so it has no Decision Matrix rank.",
        "diff_note_cap": "Differences are normal: the Decision Matrix relies on criterion weights and scores, whereas the Decision Tree relies on probabilities, returns, and cost (Net EV).",
        "matrix_sum_header": "**Decision Matrix ranking across {n} alternatives:**",
        "matrix_sum_item": "{rank}. **{alt}** — Total Score = **{score}**",
        "tree_sum_header": "**Decision Tree ranking across {n} alternatives** (High demand p = {p_high}, Low demand p = {p_low}):",
        "tree_sum_item": "{rank}. **{alt}** — Net EV = **{ev}** (Expected Return = {exp_ret})",
        "cmp_agree": "**Both techniques agree on '{best}' as #1.**",
        "cmp_disagree": "**Top choice differs:** Decision Matrix → **'{m_best}'** vs. Decision Tree → **'{t_best}'**.",
        "cmp_matrix_hdr": "**Decision Matrix Ranking:**",
        "cmp_tree_hdr": "**Decision Tree Ranking:**",
    },
    "ar": {
        "language_label": "اللغة",
        "light_mode": "☀️ الوضع النهاري",
        "dark_mode": "🌙 الوضع الليلي",
        "hero_title": "🎯 اتخذ أفضل قرار في دقائق",
        "hero_subtitle": "حدّد المشكلة، أدخل بياناتك، طبّق أسلوب أو أساليب اتخاذ القرار التي تختارها، وقارن النتائج.",
        "step_a_title": "تعريف المشكلة",
        "step_a_sub": "من صاحب القرار؟ ما المشكلة؟ وما هي البدائل المتاحة؟",
        "clear_btn": "🗑️ مسح",
        "default_btn": "📥 افتراضي",
        "company_label": "الشركة / المؤسسة",
        "company_ph": "أدخل اسم الشركة أو المؤسسة",
        "problem_label": "المشكلة المراد حلها",
        "problem_ph": "أدخل مشكلة القرار",
        "n_alts_label": "عدد البدائل",
        "alt_label": "البديل {i}",
        "alt_ph": "أدخل اسم البديل {i}",
        "err_empty_alts": "أدخل اسماً لكل بديل (أو اضغط على 'افتراضي' لتحميل بيانات نموذجية).",
        "err_dup_alts": "يجب ألا تكون أسماء البدائل مكررة.",
        "err_reserved_alts": "لا يمكن تسمية البدائل بـ 'Criterion' أو 'Type' أو 'Weight'.",
        "step_c_title": "تطبيق أساليب اتخاذ القرار",
        "step_c_sub": "اختر طريقة الحل: مصفوفة القرار، شجرة القرار، أو كلاهما للمقارنة بينهما.",
        "matrix_name": "مصفوفة القرار (Decision Matrix)",
        "matrix_desc": "تقيّم كل بديل وفق معايير بأوزان مختلفة (منفعة / تكلفة) وترتّبها حسب المجموع المرجّح.",
        "matrix_pill": "تقييم قائم على المعايير",
        "tree_name": "شجرة القرار (Decision Tree)",
        "tree_desc": "تستخدم الاحتمالات والتكاليف والعوائد لحساب العائد المتوقع وصافي القيمة المتوقعة (Net EV) لكل بديل.",
        "tree_pill": "تحليل الاحتمالات والقيمة المتوقعة",
        "warn_no_tech": "اختر أسلوباً واحداً على الأقل.",
        "calculate_btn": "احسب",
        "step_b_title": "إدخال البيانات",
        "step_b_sub": "أدخل بيانات الأسلوب أو الأساليب التي اخترتها في القسم C. يمكنك تعديل أي رقم والضغط على احسب مرة أخرى.",
        "tab_matrix_input": "المعايير والدرجات (مصفوفة القرار)",
        "tab_tree_input": "التكاليف والعوائد والاحتمال (شجرة القرار)",
        "info_tick_tech": "حدّد أسلوباً واحداً على الأقل في القسم C لإدخال بياناته.",
        "matrix_caption": "كل صف يمثل معياراً (مثل السعر، الجودة، الوقت، المخاطر). الوزن = الأهمية. النوع: 'benefit' = الأعلى أفضل، 'cost' = الأقل أفضل. استخدم الأزرار أسفل الجدول لإضافة أو حذف المعايير.",
        "add_crit_btn": "➕ إضافة معيار",
        "remove_crit_btn": "🗑️ حذف معيار",
        "remove_crit_sel": "اختر معياراً لحذفه",
        "row_label": "الصف {idx}: {name}",
        "unnamed_crit": "(معيار بدون اسم)",
        "tree_caption": "لكل بديل: تكلفته والعائد المتوقع في حال ارتفاع الطلب أو انخفاضه.",
        "add_do_nothing": "إضافة خيار '{name}' (لشجرة القرار فقط)",
        "do_nothing_help": "يتم تقييم هذا الخيار في شجرة القرار فقط ولا يدخل ضمن مصفوفة القرار.",
        "prob_high_label": "احتمال ارتفاع الطلب",
        "prob_low_caption": "احتمال انخفاض الطلب = {p_low:.2f}",
        "step_d_title": "النتائج والتوصية",
        "warn_stale_inputs": "قمت بتغيير المدخلات أو الأساليب. اضغط على احسب لتحديث النتائج.",
        "default_org": "المؤسسة",
        "default_prob_title": "مشكلة القرار",
        "rec_label": "القرار الموصى به",
        "rec_both_agree": "كلتا الطريقتين متفقتان على هذا البديل.",
        "rec_matrix_suggests": "توصية مصفوفة القرار",
        "rec_tree_suggests": "توصية شجرة القرار",
        "rec_score_note": "المجموع {score}",
        "rec_ev_note": "صافي القيمة المتوقعة {ev}",
        "rec_matrix_note": "بناءً على مصفوفة القرار · المجموع {score}",
        "rec_tree_note": "بناءً على شجرة القرار · صافي القيمة المتوقعة {ev}",
        "ranking_header": "ترتيب البدائل",
        "tab_comparison": "المقارنة",
        "matrix_formula_cap": "معادلة الخطوات: المجموع = Σ [ القيمة الفعّالة × الوزن ] (منفعة: +درجة؛ تكلفة: −درجة).",
        "tree_formula_cap": "معادلات الخطوات: العائد المتوقع = (احتمال مرتفع × عائد مرتفع) + (احتمال منخفض × عائد منخفض) | صافي القيمة = العائد المتوقع − التكلفة.",
        "tree_diagram_header": "مخطط شجرة القرار",
        "only_tree_cap": "{alts}: تم تقييمه في شجرة القرار فقط، لذلك ليس له ترتيب في مصفوفة القرار.",
        "diff_note_cap": "الاختلاف طبيعي: مصفوفة القرار تعتمد على أوزان المعايير ودرجاتها، بينما شجرة القرار تعتمد على الاحتمالات والعوائد والتكلفة.",
        "matrix_sum_header": "**ترتيب مصفوفة القرار عبر {n} بدائل:**",
        "matrix_sum_item": "{rank}. **{alt}** — المجموع = **{score}**",
        "tree_sum_header": "**ترتيب شجرة القرار عبر {n} بدائل** (احتمال مرتفع = {p_high}، احتمال منخفض = {p_low}):",
        "tree_sum_item": "{rank}. **{alt}** — صافي القيمة = **{ev}** (العائد المتوقع = {exp_ret})",
        "cmp_agree": "**كلتا الطريقتين متفقتان على '{best}' في المركز الأول.**",
        "cmp_disagree": "**اختلاف الخيار الأول:** مصفوفة القرار ← **'{m_best}'** مقابل شجرة القرار ← **'{t_best}'**.",
        "cmp_matrix_hdr": "**ترتيب مصفوفة القرار:**",
        "cmp_tree_hdr": "**ترتيب شجرة القرار:**",
    },
    "es": {
        "language_label": "Idioma",
        "light_mode": "☀️ Modo Claro",
        "dark_mode": "🌙 Modo Oscuro",
        "hero_title": "🎯 Toma la Mejor Decisión en Minutos",
        "hero_subtitle": "Define el problema, ingresa tus datos, aplica la(s) técnica(s) de decisión y compara los resultados.",
        "step_a_title": "Definición del Problema",
        "step_a_sub": "¿Quién decide, cuál es el problema y cuáles son las opciones?",
        "clear_btn": "🗑️ Limpiar",
        "default_btn": "📥 Por defecto",
        "company_label": "Empresa / Organización",
        "company_ph": "Ingresa el nombre de la empresa u organización",
        "problem_label": "Problema a resolver",
        "problem_ph": "Ingresa el problema de decisión",
        "n_alts_label": "Número de alternativas",
        "alt_label": "Alternativa {i}",
        "alt_ph": "Ingresa el nombre de la Alternativa {i}",
        "err_empty_alts": "Ingresa un nombre para cada alternativa (o haz clic en 'Por defecto' para cargar datos de ejemplo).",
        "err_dup_alts": "Los nombres de las alternativas no deben repetirse.",
        "err_reserved_alts": "Los nombres no pueden ser 'Criterion', 'Type' ni 'Weight'.",
        "step_c_title": "Aplicar Técnicas de Decisión",
        "step_c_sub": "Elige cómo resolver el problema: Matriz de Decisión, Árbol de Decisión o ambos para compararlos.",
        "matrix_name": "Matriz de Decisión",
        "matrix_desc": "Evalúa cada alternativa según criterios ponderados (beneficio / costo) y las ordena por puntuación total.",
        "matrix_pill": "Puntuación por Criterios",
        "tree_name": "Árbol de Decisión",
        "tree_desc": "Usa probabilidades, costos y retornos para calcular el Retorno Esperado y el VE Neto (Net EV) de cada alternativa.",
        "tree_pill": "Análisis de Probabilidad y VE",
        "warn_no_tech": "Selecciona al menos una técnica.",
        "calculate_btn": "Calcular",
        "step_b_title": "Entrada de Datos",
        "step_b_sub": "Ingresa los datos de la(s) técnica(s) seleccionada(s) en la Parte C. Puedes cambiar valores y volver a Calcular.",
        "tab_matrix_input": "Criterios y puntuaciones (Matriz de Decisión)",
        "tab_tree_input": "Costos, retornos y probabilidad (Árbol de Decisión)",
        "info_tick_tech": "Marca al menos una técnica en la Parte C para ingresar sus datos.",
        "matrix_caption": "Cada fila es un criterio (p. ej. Precio, Calidad, Tiempo, Riesgo). Peso = importancia. Tipo: 'benefit' = mayor es mejor, 'cost' = menor es mejor.",
        "add_crit_btn": "➕ Agregar Criterio",
        "remove_crit_btn": "🗑️ Eliminar Criterio",
        "remove_crit_sel": "Selecciona un criterio para eliminar",
        "row_label": "Fila {idx}: {name}",
        "unnamed_crit": "(Criterio sin nombre)",
        "tree_caption": "Para cada alternativa: su costo y el retorno esperado si la demanda es alta o baja.",
        "add_do_nothing": "Agregar opción '{name}' (solo Árbol de Decisión)",
        "do_nothing_help": "Esta opción se evalúa solo en el Árbol de Decisión, no en la Matriz de Decisión.",
        "prob_high_label": "Probabilidad de demanda alta",
        "prob_low_caption": "Probabilidad de demanda baja = {p_low:.2f}",
        "step_d_title": "Resultados y Recomendación",
        "warn_stale_inputs": "Cambiaste las entradas o las técnicas. Presiona Calcular para actualizar los resultados.",
        "default_org": "Organización",
        "default_prob_title": "Problema de Decisión",
        "rec_label": "DECISIÓN RECOMENDADA",
        "rec_both_agree": "Ambas técnicas coinciden en esta alternativa.",
        "rec_matrix_suggests": "LA MATRIZ DE DECISIÓN SUGIERE",
        "rec_tree_suggests": "EL ÁRBOL DE DECISIÓN SUGIERE",
        "rec_score_note": "Puntuación total {score}",
        "rec_ev_note": "VE Neto {ev}",
        "rec_matrix_note": "Según la Matriz de Decisión · puntuación total {score}",
        "rec_tree_note": "Según el Árbol de Decisión · VE Neto {ev}",
        "ranking_header": "Clasificación de alternativas",
        "tab_comparison": "Comparación",
        "matrix_formula_cap": "Fórmula paso a paso: Puntuación Total = Σ [ Valor Efectivo × Peso ] (benefit: +valor; cost: −valor).",
        "tree_formula_cap": "Fórmulas paso a paso: Retorno Esperado = (P_alta × Retorno Alto) + (P_baja × Retorno Bajo)  |  VE Neto = Retorno Esperado − Costo.",
        "tree_diagram_header": "Diagrama del árbol de decisión",
        "only_tree_cap": "{alts}: evaluado solo en el Árbol de Decisión, por lo que no tiene rango en la Matriz.",
        "diff_note_cap": "Las diferencias son normales: la Matriz usa pesos y puntuaciones, mientras que el Árbol usa probabilidades, retornos y costo.",
        "matrix_sum_header": "**Clasificación en Matriz de Decisión ({n} alternativas):**",
        "matrix_sum_item": "{rank}. **{alt}** — Puntuación Total = **{score}**",
        "tree_sum_header": "**Clasificación en Árbol de Decisión ({n} alternativas)** (demanda alta p = {p_high}, baja p = {p_low}):",
        "tree_sum_item": "{rank}. **{alt}** — VE Neto = **{ev}** (Retorno Esperado = {exp_ret})",
        "cmp_agree": "**Ambas técnicas coinciden en '{best}' como #1.**",
        "cmp_disagree": "**La mejor opción difiere:** Matriz → **'{m_best}'** vs. Árbol → **'{t_best}'**.",
        "cmp_matrix_hdr": "**Clasificación de Matriz de Decisión:**",
        "cmp_tree_hdr": "**Clasificación de Árbol de Decisión:**",
    },
    "fr": {
        "language_label": "Langue",
        "light_mode": "☀️ Mode Clair",
        "dark_mode": "🌙 Mode Sombre",
        "hero_title": "🎯 Prenez la Meilleure Décision en Quelques Minutes",
        "hero_subtitle": "Définissez le problème, saisissez vos données, appliquez la ou les méthodes de décision et comparez les résultats.",
        "step_a_title": "Définition du Problème",
        "step_a_sub": "Qui décide, quel est le problème et quelles sont les options ?",
        "clear_btn": "🗑️ Effacer",
        "default_btn": "📥 Par défaut",
        "company_label": "Entreprise / Organisation",
        "company_ph": "Entrez le nom de l'entreprise ou de l'organisation",
        "problem_label": "Problème à résoudre",
        "problem_ph": "Entrez le problème de décision",
        "n_alts_label": "Nombre d'alternatives",
        "alt_label": "Alternative {i}",
        "alt_ph": "Entrez le nom de l'Alternative {i}",
        "err_empty_alts": "Entrez un nom pour chaque alternative (ou cliquez sur 'Par défaut' pour charger des données exemples).",
        "err_dup_alts": "Les noms des alternatives ne doivent pas être en double.",
        "err_reserved_alts": "Les noms ne peuvent pas être 'Criterion', 'Type' ou 'Weight'.",
        "step_c_title": "Appliquer les Méthodes de Décision",
        "step_c_sub": "Choisissez comment résoudre le problème : Matrice de Décision, Arbre de Décision ou les deux pour comparer.",
        "matrix_name": "Matrice de Décision",
        "matrix_desc": "Évalue chaque alternative selon des critères pondérés (bénéfice / coût) et les classe selon le score total.",
        "matrix_pill": "Score par Critères",
        "tree_name": "Arbre de Décision",
        "tree_desc": "Utilise probabilités, coûts et gains pour calculer le Gain Attendu et la VAN / Net EV de chaque alternative.",
        "tree_pill": "Analyse Probabilités & EV",
        "warn_no_tech": "Sélectionnez au moins une méthode.",
        "calculate_btn": "Calculer",
        "step_b_title": "Saisie des Données",
        "step_b_sub": "Saisissez les données de la ou des méthodes choisies en Partie C. Vous pouvez modifier les valeurs et recalculer.",
        "tab_matrix_input": "Critères et scores (Matrice de Décision)",
        "tab_tree_input": "Coûts, gains et probabilité (Arbre de Décision)",
        "info_tick_tech": "Cochez au moins une méthode en Partie C pour saisir ses données.",
        "matrix_caption": "Chaque ligne est un critère (ex. Prix, Qualité, Temps, Risque). Poids = importance. Type : 'benefit' = plus élevé est mieux, 'cost' = plus faible est mieux.",
        "add_crit_btn": "➕ Ajouter un Critère",
        "remove_crit_btn": "🗑️ Supprimer un Critère",
        "remove_crit_sel": "Sélectionnez un critère à supprimer",
        "row_label": "Ligne {idx} : {name}",
        "unnamed_crit": "(Critère sans nom)",
        "tree_caption": "Pour chaque alternative : son coût et le gain attendu si la demande est forte ou faible.",
        "add_do_nothing": "Ajouter l'option '{name}' (Arbre de Décision uniquement)",
        "do_nothing_help": "Cette option est évaluée uniquement dans l'Arbre de Décision, pas dans la Matrice.",
        "prob_high_label": "Probabilité de forte demande",
        "prob_low_caption": "Probabilité de faible demande = {p_low:.2f}",
        "step_d_title": "Résultats et Recommandation",
        "warn_stale_inputs": "Vous avez modifié les entrées ou les méthodes. Cliquez sur Calculer pour actualiser les résultats.",
        "default_org": "Organisation",
        "default_prob_title": "Problème de Décision",
        "rec_label": "DÉCISION RECOMMANDÉE",
        "rec_both_agree": "Les deux méthodes s'accordent sur cette alternative.",
        "rec_matrix_suggests": "LA MATRICE DE DÉCISION SUGGÈRE",
        "rec_tree_suggests": "L'ARBRE DE DÉCISION SUGGÈRE",
        "rec_score_note": "Score total {score}",
        "rec_ev_note": "Net EV {ev}",
        "rec_matrix_note": "Selon la Matrice de Décision · score total {score}",
        "rec_tree_note": "Selon l'Arbre de Décision · Net EV {ev}",
        "ranking_header": "Classement des alternatives",
        "tab_comparison": "Comparaison",
        "matrix_formula_cap": "Formule étape par étape : Score Total = Σ [ Valeur Effective × Poids ] (benefit : +score ; cost : −score).",
        "tree_formula_cap": "Formules étape par étape : Gain Attendu = (P_haute × Gain Haut) + (P_basse × Gain Bas)  |  Net EV = Gain Attendu − Coût.",
        "tree_diagram_header": "Diagramme de l'arbre de décision",
        "only_tree_cap": "{alts} : évalué uniquement dans l'Arbre de Décision, sans rang dans la Matrice.",
        "diff_note_cap": "Les écarts sont normaux : la Matrice repose sur les critères et poids, tandis que l'Arbre repose sur les probabilités, gains et coûts.",
        "matrix_sum_header": "**Classement Matrice de Décision ({n} alternatives) :**",
        "matrix_sum_item": "{rank}. **{alt}** — Score Total = **{score}**",
        "tree_sum_header": "**Classement Arbre de Décision ({n} alternatives)** (demande haute p = {p_high}, basse p = {p_low}) :",
        "tree_sum_item": "{rank}. **{alt}** — Net EV = **{ev}** (Gain Attendu = {exp_ret})",
        "cmp_agree": "**Les deux méthodes s'accordent sur '{best}' en #1.**",
        "cmp_disagree": "**Le premier choix diffère :** Matrice → **'{m_best}'** vs. Arbre → **'{t_best}'**.",
        "cmp_matrix_hdr": "**Classement Matrice de Décision :**",
        "cmp_tree_hdr": "**Classement Arbre de Décision :**",
    },
    "zh": {
        "language_label": "语言",
        "light_mode": "☀️ 浅色模式",
        "dark_mode": "🌙 深色模式",
        "hero_title": "🎯 几分钟内做出最佳决策",
        "hero_subtitle": "定义问题、输入数据、选择决策方法并对比分析结果。",
        "step_a_title": "问题定义",
        "step_a_sub": "谁在做决策？面临什么问题？有哪些可选方案？",
        "clear_btn": "🗑️ 清空",
        "default_btn": "📥 默认示例",
        "company_label": "公司 / 组织",
        "company_ph": "输入公司或组织名称",
        "problem_label": "待解决的问题",
        "problem_ph": "输入决策问题",
        "n_alts_label": "备选方案数量",
        "alt_label": "方案 {i}",
        "alt_ph": "输入方案 {i} 名称",
        "err_empty_alts": "请为每个备选方案输入名称（或点击“默认示例”加载样例数据）。",
        "err_dup_alts": "备选方案名称不能重复。",
        "err_reserved_alts": "方案名称不能为 'Criterion'、'Type' 或 'Weight'。",
        "step_c_title": "选择决策方法",
        "step_c_sub": "选择求解方式：决策矩阵、决策树，或两者兼用以进行对比。",
        "matrix_name": "决策矩阵 (Decision Matrix)",
        "matrix_desc": "按加权准则（效益 / 成本）对各方案打分，并按总分排序。",
        "matrix_pill": "多准则加权评分",
        "tree_name": "决策树 (Decision Tree)",
        "tree_desc": "结合概率、成本与收益计算各方案的期望收益与净期望值（Net EV）。",
        "tree_pill": "概率与期望值分析",
        "warn_no_tech": "请至少选择一种方法。",
        "calculate_btn": "计算",
        "step_b_title": "数据输入",
        "step_b_sub": "输入 C 部分所选方法的数据。随时修改数值后再次点击“计算”。",
        "tab_matrix_input": "准则与得分（决策矩阵）",
        "tab_tree_input": "成本、收益与概率（决策树）",
        "info_tick_tech": "请在 C 部分至少勾选一种方法以输入数据。",
        "matrix_caption": "每一行为一个准则（如价格、质量、时间、风险）。权重 = 重要程度。类型：'benefit' 越高越好，'cost' 越低越好。可随时在表格下方添加或删除准则。",
        "add_crit_btn": "➕ 添加准则",
        "remove_crit_btn": "🗑️ 删除准则",
        "remove_crit_sel": "选择要删除的准则",
        "row_label": "第 {idx} 行：{name}",
        "unnamed_crit": "（未命名准则）",
        "tree_caption": "为每个方案输入成本，以及高需求与低需求下的预期收益。",
        "add_do_nothing": "添加“{name}”选项（仅用于决策树）",
        "do_nothing_help": "该选项仅在决策树中评估，不包含在决策矩阵中。",
        "prob_high_label": "高需求概率",
        "prob_low_caption": "低需求概率 = {p_low:.2f}",
        "step_d_title": "结果与建议",
        "warn_stale_inputs": "输入或方法已更改，请点击“计算”刷新结果。",
        "default_org": "组织",
        "default_prob_title": "决策问题",
        "rec_label": "推荐决策",
        "rec_both_agree": "两种方法均推荐该方案。",
        "rec_matrix_suggests": "决策矩阵建议",
        "rec_tree_suggests": "决策树建议",
        "rec_score_note": "总分 {score}",
        "rec_ev_note": "净期望值 {ev}",
        "rec_matrix_note": "基于决策矩阵 · 总分 {score}",
        "rec_tree_note": "基于决策树 · 净期望值 {ev}",
        "ranking_header": "方案排名",
        "tab_comparison": "对比分析",
        "matrix_formula_cap": "计算步骤公式：总分 = Σ [ 有效得分 × 权重 ]（benefit：+得分；cost：−得分）。",
        "tree_formula_cap": "计算步骤公式：期望收益 = (高需求概率 × 高需求收益) + (低需求概率 × 低需求收益)  |  净期望值 = 期望收益 − 成本。",
        "tree_diagram_header": "决策树结构图",
        "only_tree_cap": "{alts}：仅在决策树中评估，因此无决策矩阵排名。",
        "diff_note_cap": "结果差异属于正常现象：决策矩阵侧重准则权重与得分，决策树侧重概率、收益与成本（Net EV）。",
        "matrix_sum_header": "**决策矩阵排名（共 {n} 个方案）：**",
        "matrix_sum_item": "{rank}. **{alt}** — 总分 = **{score}**",
        "tree_sum_header": "**决策树排名（共 {n} 个方案）**（高需求 p = {p_high}，低需求 p = {p_low}）：",
        "tree_sum_item": "{rank}. **{alt}** — 净期望值 = **{ev}**（期望收益 = {exp_ret}）",
        "cmp_agree": "**两种方法一致推选“{best}”为第 1 名。**",
        "cmp_disagree": "**首选方案不同：** 决策矩阵 → **“{m_best}”** vs. 决策树 → **“{t_best}”**。",
        "cmp_matrix_hdr": "**决策矩阵排名：**",
        "cmp_tree_hdr": "**决策树排名：**",
    },
}

# ---------------------------------------------------------------- session state init
if "lang_code" not in st.session_state:
    st.session_state["lang_code"] = "en"
if "theme_mode" not in st.session_state:
    st.session_state["theme_mode"] = "dark"


def toggle_theme_mode():
    st.session_state["theme_mode"] = (
        "light" if st.session_state["theme_mode"] == "dark" else "dark"
    )


top_left, top_mid, top_right = st.columns([4.3, 1.6, 1.6])
with top_mid:
    selected_lang = st.selectbox(
        TRANSLATIONS[st.session_state["lang_code"]]["language_label"],
        options=LANG_OPTIONS,
        index=LANG_OPTIONS.index(st.session_state["lang_code"]),
        format_func=lambda code: LANG_LABELS[code],
        key="lang_selector",
        label_visibility="collapsed",
    )
    st.session_state["lang_code"] = selected_lang

LANG = st.session_state["lang_code"]
T = TRANSLATIONS[LANG]
IS_RTL = LANG == "ar"
DIR_ATTR = "rtl" if IS_RTL else "ltr"
TEXT_ALIGN = "right" if IS_RTL else "left"

with top_right:
    st.button(
        T["light_mode"] if st.session_state["theme_mode"] == "dark" else T["dark_mode"],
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
        margin-inline-end: 10px; box-shadow: 0 4px 12px rgba(99, 102, 241, 0.35);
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
    .flex-table tbody tr:last-child td { border-bottom: none; }
    .flex-table tbody tr:hover td { background: rgba(56, 189, 248, 0.06); }
    .flex-steps-cell { line-height: 1.55; min-width: 240px; }
    .flex-step-line { display: block; padding: 1px 0; }
    .flex-step-total {
        display: block; margin-top: 4px; padding-top: 4px;
        border-top: 1px dashed rgba(125, 211, 252, 0.35);
        font-weight: 800; color: #38bdf8;
    }

    div[data-baseweb="input"] > div,
    div[data-baseweb="select"] > div,
    div[data-baseweb="select"] [data-baseweb="input"],
    div[data-baseweb="select"] input {
        background-color: #0f172a !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }
    div[data-baseweb="input"] > div,
    div[data-baseweb="select"] > div {
        border: 1.5px solid rgba(56, 189, 248, 0.45) !important;
        border-radius: 12px !important;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.38) !important;
        transition: all 0.2s ease !important;
    }
    div[data-baseweb="input"] > div:hover,
    div[data-baseweb="select"] > div:hover,
    div[data-baseweb="select"] > div:focus-within {
        border-color: #38bdf8 !important;
        box-shadow: 0 0 0 2px rgba(56, 189, 248, 0.22) !important;
    }
    div[data-baseweb="input"] input,
    div[data-baseweb="select"] span,
    div[data-baseweb="select"] div,
    div[data-baseweb="select"] svg {
        color: #ffffff !important;
        fill: #e2e8f0 !important;
        -webkit-text-fill-color: #ffffff !important;
    }
    div[data-baseweb="input"] input::placeholder {
        color: #64748b !important;
        -webkit-text-fill-color: #64748b !important;
    }

    /* Dropdown / listbox in Dark mode */
    [data-testid="stSelectboxVirtualDropdown"],
    div[role="listbox"],
    ul[role="listbox"] {
        background-color: #0f172a !important;
        color: #f8fafc !important;
        border: 1.5px solid rgba(56, 189, 248, 0.48) !important;
        border-radius: 12px !important;
        box-shadow: 0 14px 32px rgba(0, 0, 0, 0.65) !important;
    }
    [data-testid="stSelectboxVirtualDropdown"] [role="option"],
    div[role="listbox"] [role="option"] {
        background-color: transparent !important;
        color: #f1f5f9 !important;
        -webkit-text-fill-color: #f1f5f9 !important;
        padding: 0.55rem 0.85rem !important;
        font-weight: 600 !important;
    }
    [data-testid="stSelectboxVirtualDropdown"] [role="option"]:hover,
    div[role="listbox"] [role="option"]:hover {
        background-color: rgba(56, 189, 248, 0.16) !important;
        color: #ffffff !important;
        -webkit-text-fill-color: #ffffff !important;
    }
    [data-testid="stSelectboxVirtualDropdown"] [aria-selected="true"],
    div[role="listbox"] [aria-selected="true"] {
        background: linear-gradient(135deg, rgba(14, 165, 233, 0.28), rgba(99, 102, 241, 0.28)) !important;
        color: #7dd3fc !important;
        -webkit-text-fill-color: #7dd3fc !important;
        font-weight: 700 !important;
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
        margin-inline-end: 10px; box-shadow: 0 4px 10px rgba(99, 102, 241, 0.25);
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
    .flex-table tbody tr:last-child td { border-bottom: none; }
    .flex-table tbody tr:hover td { background: #f8fafc; }
    .flex-steps-cell { line-height: 1.55; min-width: 240px; }
    .flex-step-line { display: block; padding: 1px 0; }
    .flex-step-total {
        display: block; margin-top: 4px; padding-top: 4px;
        border-top: 1px dashed #94a3b8;
        font-weight: 800; color: #0369a1;
    }

    div[data-baseweb="input"] > div,
    div[data-baseweb="select"] > div,
    div[data-baseweb="select"] [data-baseweb="input"],
    div[data-baseweb="select"] input {
        background-color: #ffffff !important;
        color: #0f172a !important;
        -webkit-text-fill-color: #0f172a !important;
    }
    div[data-baseweb="input"] > div,
    div[data-baseweb="select"] > div {
        border: 1.5px solid #64748b !important;
        border-radius: 12px !important;
        box-shadow: 0 3px 10px rgba(15, 23, 42, 0.08) !important;
        transition: all 0.2s ease !important;
    }
    div[data-baseweb="input"] > div:hover,
    div[data-baseweb="select"] > div:hover,
    div[data-baseweb="select"] > div:focus-within {
        border-color: #0284c7 !important;
        box-shadow: 0 0 0 2px rgba(2, 132, 199, 0.16) !important;
    }
    div[data-baseweb="input"] input,
    div[data-baseweb="select"] span,
    div[data-baseweb="select"] div,
    div[data-baseweb="select"] svg {
        color: #0f172a !important;
        fill: #334155 !important;
        -webkit-text-fill-color: #0f172a !important;
    }
    div[data-baseweb="input"] input::placeholder {
        color: #94a3b8 !important;
        -webkit-text-fill-color: #94a3b8 !important;
    }

    /* Dropdown / listbox in Light mode */
    [data-testid="stSelectboxVirtualDropdown"],
    div[role="listbox"],
    ul[role="listbox"] {
        background-color: #ffffff !important;
        color: #0f172a !important;
        border: 1.5px solid #94a3b8 !important;
        border-radius: 12px !important;
        box-shadow: 0 12px 28px rgba(15, 23, 42, 0.14) !important;
    }
    [data-testid="stSelectboxVirtualDropdown"] [role="option"],
    div[role="listbox"] [role="option"] {
        background-color: transparent !important;
        color: #0f172a !important;
        -webkit-text-fill-color: #0f172a !important;
        padding: 0.55rem 0.85rem !important;
        font-weight: 600 !important;
    }
    [data-testid="stSelectboxVirtualDropdown"] [role="option"]:hover,
    div[role="listbox"] [role="option"]:hover {
        background-color: #f0f9ff !important;
        color: #0369a1 !important;
        -webkit-text-fill-color: #0369a1 !important;
    }
    [data-testid="stSelectboxVirtualDropdown"] [aria-selected="true"],
    div[role="listbox"] [aria-selected="true"] {
        background-color: #e0f2fe !important;
        color: #0369a1 !important;
        -webkit-text-fill-color: #0369a1 !important;
        font-weight: 700 !important;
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

DIR_CSS = f"""
<style>
[data-testid="stAppViewContainer"] .main .block-container {{
    direction: {DIR_ATTR};
    text-align: {TEXT_ALIGN};
}}
.flex-table thead th, .flex-table tbody td {{
    text-align: {TEXT_ALIGN};
}}
.st-key-lang_selector [data-baseweb="select"] > div {{
    direction: {DIR_ATTR} !important;
    text-align: {TEXT_ALIGN} !important;
    padding-inline: 0.75rem !important;
    min-height: 42px !important;
}}
.st-key-lang_selector [data-baseweb="select"] [data-baseweb="input"],
.st-key-lang_selector [data-baseweb="select"] [data-baseweb="input"] > div,
.st-key-lang_selector [data-baseweb="select"] input {{
    background-color: transparent !important;
    border: none !important;
    box-shadow: none !important;
}}
.st-key-lang_selector [data-baseweb="select"] span,
.st-key-lang_selector [data-baseweb="select"] input,
[data-testid="stSelectboxVirtualDropdown"] [role="option"],
div[role="listbox"] [role="option"] {{
    direction: {DIR_ATTR} !important;
    text-align: {TEXT_ALIGN} !important;
    unicode-bidi: isolate !important;
}}
</style>
"""

COMMON_CSS = f"""
<style>
.stButton > button[kind="primary"] {{
    background: linear-gradient(135deg, #06b6d4 0%, #6366f1 55%, #9333ea 100%) !important;
    color: #ffffff !important;
    border: 1.5px solid rgba(255, 255, 255, 0.25) !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    box-shadow: 0 6px 18px rgba(99, 102, 241, 0.35);
    transition: all 0.2s ease !important;
}}
.stButton > button[kind="primary"]:hover {{ filter: brightness(1.08); transform: translateY(-1px); }}
.stButton > button[kind="primary"]:disabled {{ opacity: 0.45 !important; color: #cbd5e1 !important; }}

[data-testid="stAlert"] {{
    background-color: #f8fafc !important;
    border: 1.5px solid #94a3b8 !important;
    border-radius: 12px !important;
}}
[data-testid="stAlert"] p,
[data-testid="stAlert"] li,
[data-testid="stAlert"] div,
[data-testid="stAlert"] span,
[data-testid="stAlert"] a {{
    color: #000000 !important;
    -webkit-text-fill-color: #000000 !important;
    font-weight: 600 !important;
}}
[data-testid="stAlert"] svg {{
    fill: #0f172a !important;
    color: #0f172a !important;
}}
</style>
<div class="hero" dir="{DIR_ATTR}">
  <h1>{html.escape(T["hero_title"])}</h1>
  <p>{html.escape(T["hero_subtitle"])}</p>
</div>
"""

st.markdown(THEME_CSS + DIR_CSS + COMMON_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------------- helpers
def default_at(values, i):
    return values[i] if i < len(values) else 0.0


def step_header(letter, title, subtitle=""):
    st.markdown(
        f'<span class="step-badge" dir="{DIR_ATTR}">{html.escape(letter)}</span>'
        f'<span class="step-title" dir="{DIR_ATTR}">{html.escape(title)}</span>',
        unsafe_allow_html=True,
    )
    if subtitle:
        st.caption(subtitle)


def best_card(label, name, note=""):
    return (
        f'<div class="best-card" dir="{DIR_ATTR}"><div class="label">{html.escape(label)}</div>'
        f'<div class="name">🏆 {html.escape(str(name))}</div>'
        f'<div class="note">{html.escape(note)}</div></div>'
    )


def technique_card(variant, title, desc, pill_text):
    card_cls = "tech-card-matrix" if variant == "matrix" else "tech-card-tree"
    pill_cls = "tech-pill-matrix" if variant == "matrix" else "tech-pill-tree"
    return (
        f'<div class="tech-card {card_cls}" dir="{DIR_ATTR}">'
        f'<div class="tech-card-title">{html.escape(title)}</div>'
        f'<p class="tech-card-desc">{html.escape(desc)}</p>'
        f'<span class="{pill_cls}">{html.escape(pill_text)}</span>'
        f"</div>"
    )


def render_flex_table(df, multiline_cols=None, dir_attr="ltr"):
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
        f'<div class="flex-table-wrap" dir="{dir_attr}">'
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


def format_matrix_summary(m_res, t_dict):
    df = m_res["results_df"].sort_values("Rank")
    n_alts = len(df)
    lines = [t_dict["matrix_sum_header"].format(n=n_alts), ""]
    for _, row in df.iterrows():
        lines.append(
            t_dict["matrix_sum_item"].format(
                rank=int(row["Rank"]),
                alt=row["Alternative"],
                score=f"{float(row['Total Score']):g}",
            )
        )
    return "\n".join(lines)


def format_tree_summary(t_res, tree_data, t_dict):
    df = t_res["results_df"].sort_values("Rank")
    n_alts = len(df)
    p_high = tree_data[4] if tree_data else 0.0
    p_low = round(1.0 - p_high, 6)
    lines = [
        t_dict["tree_sum_header"].format(
            n=n_alts,
            p_high=f"{p_high:g}",
            p_low=f"{p_low:g}",
        ),
        "",
    ]
    for _, row in df.iterrows():
        lines.append(
            t_dict["tree_sum_item"].format(
                rank=int(row["Rank"]),
                alt=row["Alternative"],
                ev=f"{float(row['Net EV']):g}",
                exp_ret=f"{float(row['Expected Return']):g}",
            )
        )
    return "\n".join(lines)


def format_comparison_summary(m_res, t_res, cmp_res, t_dict):
    m_df = m_res["results_df"].sort_values("Rank")
    t_df = t_res["results_df"].sort_values("Rank")

    header = (
        t_dict["cmp_agree"].format(best=cmp_res["matrix_best"])
        if cmp_res["agreed"]
        else t_dict["cmp_disagree"].format(
            m_best=cmp_res["matrix_best"],
            t_best=cmp_res["tree_best"],
        )
    )

    lines = [header, "", t_dict["cmp_matrix_hdr"]]
    for _, r in m_df.iterrows():
        lines.append(
            t_dict["matrix_sum_item"].format(
                rank=int(r["Rank"]),
                alt=r["Alternative"],
                score=f"{float(r['Total Score']):g}",
            )
        )

    lines.extend(["", t_dict["cmp_tree_hdr"]])
    for _, r in t_df.iterrows():
        lines.append(
            t_dict["tree_sum_item"].format(
                rank=int(r["Rank"]),
                alt=r["Alternative"],
                ev=f"{float(r['Net EV']):g}",
                exp_ret=f"{float(r['Expected Return']):g}",
            )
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


def matrix_inputs(alts, use_default=False, preset_gen=0, t_dict=TRANSLATIONS["en"]):
    st.caption(t_dict["matrix_caption"])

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
        if st.button(
            t_dict["add_crit_btn"],
            key=f"add_crit_{editor_key}",
            type="secondary",
            use_container_width=True,
        ):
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
        display_name = c_name if c_name else t_dict["unnamed_crit"]
        row_labels.append(t_dict["row_label"].format(idx=idx + 1, name=display_name))

    with sel_col:
        selected_idx = st.selectbox(
            t_dict["remove_crit_sel"],
            options=list(range(len(row_labels))),
            format_func=lambda i: row_labels[i] if i < len(row_labels) else "",
            key=f"sel_crit_{editor_key}",
            label_visibility="collapsed",
            disabled=len(row_labels) <= 1,
        )

    with del_col:
        if st.button(
            t_dict["remove_crit_btn"],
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


def tree_inputs(alts, use_default=False, preset_gen=0, t_dict=TRANSLATIONS["en"]):
    st.caption(t_dict["tree_caption"])

    root_label = DEFAULT_ROOT_LABEL

    name_taken = DO_NOTHING.lower() in {a.lower() for a in alts}
    include_do_nothing = st.checkbox(
        t_dict["add_do_nothing"].format(name=DO_NOTHING),
        value=use_default,
        disabled=name_taken,
        help=t_dict["do_nothing_help"],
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
    prob_high = st.slider(t_dict["prob_high_label"], 0.0, 1.0, default_prob, 0.05)
    st.caption(t_dict["prob_low_caption"].format(p_low=1 - prob_high))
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
    hdr_col, clr_col, def_col = st.columns([5.2, 1.1, 1.1])
    with hdr_col:
        step_header("A", T["step_a_title"], T["step_a_sub"])
    with clr_col:
        st.button(T["clear_btn"], type="secondary", use_container_width=True, on_click=clear_all_inputs)
    with def_col:
        st.button(T["default_btn"], type="secondary", use_container_width=True, on_click=load_default_inputs)

    c1, c2 = st.columns(2)
    company_name = c1.text_input(
        T["company_label"],
        placeholder=T["company_ph"],
        key="company_input",
    )
    problem_title = c2.text_input(
        T["problem_label"],
        placeholder=T["problem_ph"],
        key="problem_input",
    )

    n_alts = int(
        st.number_input(
            T["n_alts_label"],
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
                T["alt_label"].format(i=i + 1),
                placeholder=T["alt_ph"].format(i=i + 1),
                key=f"alt_{i}",
            )
            .strip()
        )

if any(a == "" for a in alts):
    st.info(T["err_empty_alts"])
    st.stop()
if len({a.lower() for a in alts}) != len(alts):
    st.error(T["err_dup_alts"])
    st.stop()
if any(a.lower() in RESERVED_NAMES for a in alts):
    st.error(T["err_reserved_alts"])
    st.stop()

cont_b = st.container(border=True)
cont_c = st.container(border=True)

# ------------------------------------------------ C. Apply Decision Techniques
with cont_c:
    step_header("C", T["step_c_title"], T["step_c_sub"])
    t1, t2 = st.columns(2)
    with t1:
        st.markdown(
            technique_card(
                "matrix",
                T["matrix_name"],
                T["matrix_desc"],
                T["matrix_pill"],
            ),
            unsafe_allow_html=True,
        )
        use_matrix = st.checkbox(T["matrix_name"], value=True, key="use_matrix_cb")
    with t2:
        st.markdown(
            technique_card(
                "tree",
                T["tree_name"],
                T["tree_desc"],
                T["tree_pill"],
            ),
            unsafe_allow_html=True,
        )
        use_tree = st.checkbox(T["tree_name"], value=True, key="use_tree_cb")
    if not (use_matrix or use_tree):
        st.warning(T["warn_no_tech"])
    calculate = st.button(T["calculate_btn"], type="primary", disabled=not (use_matrix or use_tree))

# ------------------------------------------------------------ B. Data Input
matrix_df = tree_df = prob_high = None
tree_alts = []
root_label = DEFAULT_ROOT_LABEL

with cont_b:
    step_header("B", T["step_b_title"], T["step_b_sub"])
    labels = []
    if use_matrix:
        labels.append(T["tab_matrix_input"])
    if use_tree:
        labels.append(T["tab_tree_input"])

    if not labels:
        st.info(T["info_tick_tech"])
    else:
        tabs = st.tabs(labels)
        pos = 0
        if use_matrix:
            with tabs[pos]:
                matrix_df = matrix_inputs(alts, use_default=use_default_data, preset_gen=preset_gen, t_dict=T)
            pos += 1
        if use_tree:
            with tabs[pos]:
                tree_alts, tree_df, prob_high, root_label = tree_inputs(
                    alts, use_default=use_default_data, preset_gen=preset_gen, t_dict=T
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
            "company": company_name.strip() or T["default_org"],
            "problem": problem_title.strip() or T["default_prob_title"],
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
        step_header("D", T["step_d_title"])
        if state["sig"] != current_sig:
            st.warning(T["warn_stale_inputs"])

        st.markdown(f"### {state['company']}")
        st.caption(state["problem"])

        # --- recommended decision
        if cmp_res is not None and cmp_res["agreed"]:
            st.markdown(
                best_card(T["rec_label"], cmp_res["matrix_best"], T["rec_both_agree"]),
                unsafe_allow_html=True,
            )
        elif cmp_res is not None:
            b1, b2 = st.columns(2)
            b1.markdown(
                best_card(
                    T["rec_matrix_suggests"],
                    cmp_res["matrix_best"],
                    T["rec_score_note"].format(score=f"{m_res['best_score']:g}"),
                ),
                unsafe_allow_html=True,
            )
            b2.markdown(
                best_card(
                    T["rec_tree_suggests"],
                    cmp_res["tree_best"],
                    T["rec_ev_note"].format(ev=f"{t_res['best_net_ev']:g}"),
                ),
                unsafe_allow_html=True,
            )
        elif m_res is not None:
            st.markdown(
                best_card(
                    T["rec_label"],
                    m_res["best_alternative"],
                    T["rec_matrix_note"].format(score=f"{m_res['best_score']:g}"),
                ),
                unsafe_allow_html=True,
            )
        elif t_res is not None:
            st.markdown(
                best_card(
                    T["rec_label"],
                    t_res["best_alternative"],
                    T["rec_tree_note"].format(ev=f"{t_res['best_net_ev']:g}"),
                ),
                unsafe_allow_html=True,
            )

        # --- ranking
        st.markdown(f"#### {T['ranking_header']}")
        rank_cols = st.columns(int(m_res is not None) + int(t_res is not None))
        k = 0
        if m_res is not None:
            with rank_cols[k]:
                render_ranking(m_res["results_df"], "Total Score", T["matrix_name"])
            k += 1
        if t_res is not None:
            with rank_cols[k]:
                render_ranking(t_res["results_df"], "Net EV", T["tree_name"])

        # --- details with step-by-step calculations inside the tables
        tab_labels = []
        if m_res is not None:
            tab_labels.append(T["matrix_name"])
        if t_res is not None:
            tab_labels.append(T["tree_name"])
        if cmp_res is not None:
            tab_labels.append(T["tab_comparison"])
        res_tabs = st.tabs(tab_labels)
        pos = 0

        if m_res is not None:
            with res_tabs[pos]:
                st.caption(T["matrix_formula_cap"])
                matrix_steps_df = build_matrix_steps_df(m_res, state.get("matrix_inputs"))
                render_flex_table(matrix_steps_df, multiline_cols=["Calculation Steps"], dir_attr=DIR_ATTR)
                st.bar_chart(m_res["results_df"].set_index("Alternative")["Total Score"])
                st.info(format_matrix_summary(m_res, T))
            pos += 1

        if t_res is not None:
            with res_tabs[pos]:
                st.caption(T["tree_formula_cap"])
                tree_steps_df = build_tree_steps_df(t_res, state.get("tree_inputs"))
                render_flex_table(tree_steps_df, dir_attr=DIR_ATTR)
                st.bar_chart(t_res["results_df"].set_index("Alternative")[["Expected Return", "Net EV"]])
                st.markdown(f"**{T['tree_diagram_header']}**")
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
                st.info(format_tree_summary(t_res, state["tree_inputs"], T))
            pos += 1

        if cmp_res is not None:
            with res_tabs[pos]:
                render_flex_table(cmp_res["comparison_df"].astype(str), dir_attr=DIR_ATTR)
                matrix_names = set(m_res["results_df"]["Alternative"])
                only_tree = [a for a in state["tree_inputs"][0] if a not in matrix_names]
                if only_tree:
                    st.caption(T["only_tree_cap"].format(alts=", ".join(only_tree)))
                if cmp_res["agreed"]:
                    st.success(format_comparison_summary(m_res, t_res, cmp_res, T))
                else:
                    st.warning(format_comparison_summary(m_res, t_res, cmp_res, T))
                    st.caption(T["diff_note_cap"])
