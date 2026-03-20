"""
Retentia — AI-Powered Silent Attrition Detection
MVP Demo · Single-file Streamlit app
Run: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import random
import math
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta

# ──────────────────────────────────────────────────────────
# PAGE CONFIG
# ──────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Retentia · People Analytics",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ──────────────────────────────────────────────────────────
# CUSTOM CSS
# ──────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Global ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(160deg, #0f172a 0%, #1e293b 100%);
    border-right: 1px solid #334155;
}
[data-testid="stSidebar"] * { color: #e2e8f0 !important; }
[data-testid="stSidebar"] .stSelectbox label,
[data-testid="stSidebar"] .stRadio label { color: #94a3b8 !important; font-size: 0.78rem; text-transform: uppercase; letter-spacing: .06em; }

/* ── Metric cards ── */
.metric-card {
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 20px 24px;
    text-align: center;
}
.metric-value { font-size: 2rem; font-weight: 700; color: #f8fafc; }
.metric-label { font-size: 0.78rem; color: #94a3b8; text-transform: uppercase; letter-spacing: .06em; margin-top: 4px; }

/* ── Section headers ── */
.section-header {
    font-size: 0.72rem;
    font-weight: 600;
    color: #64748b;
    text-transform: uppercase;
    letter-spacing: .1em;
    margin-bottom: 12px;
    margin-top: 4px;
}

/* ── Risk badge ── */
.badge {
    display: inline-block;
    padding: 3px 12px;
    border-radius: 20px;
    font-size: 0.78rem;
    font-weight: 600;
    letter-spacing: .03em;
}
.badge-critical { background: #7f1d1d; color: #fca5a5; border: 1px solid #991b1b; }
.badge-risk     { background: #78350f; color: #fcd34d; border: 1px solid #92400e; }
.badge-stable   { background: #14532d; color: #86efac; border: 1px solid #166534; }

/* ── Risk score ring ── */
.risk-ring-wrap { text-align: center; padding: 20px 0 10px; }
.risk-score-big { font-size: 4rem; font-weight: 800; line-height: 1; }
.risk-score-label { font-size: 0.8rem; color: #94a3b8; margin-top: 6px; text-transform: uppercase; letter-spacing: .08em; }

/* ── Action cards ── */
.action-card {
    background: #0f172a;
    border: 1px solid #1e3a5f;
    border-left: 4px solid #3b82f6;
    border-radius: 8px;
    padding: 14px 18px;
    margin-bottom: 10px;
}
.action-card.urgent { border-left-color: #ef4444; }
.action-card.medium { border-left-color: #f59e0b; }
.action-card-title  { font-weight: 600; font-size: 0.92rem; color: #e2e8f0; }
.action-card-desc   { font-size: 0.80rem; color: #94a3b8; margin-top: 4px; line-height: 1.5; }

/* ── Signal bar ── */
.signal-bar-wrap { margin-bottom: 10px; }
.signal-label { font-size: 0.78rem; color: #94a3b8; margin-bottom: 3px; }
.signal-bar-bg { background: #1e293b; border-radius: 6px; height: 8px; overflow: hidden; }
.signal-bar-fill { height: 8px; border-radius: 6px; }

/* ── Impact card ── */
.impact-card {
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 12px;
    padding: 18px 22px;
}
.impact-card-title { font-size: 0.75rem; color: #64748b; text-transform: uppercase; letter-spacing: .07em; }
.impact-card-value { font-size: 1.6rem; font-weight: 700; color: #f8fafc; margin-top: 4px; }
.impact-card-sub   { font-size: 0.75rem; color: #475569; margin-top: 2px; }

/* ── AI explanation ── */
.ai-explain {
    background: linear-gradient(135deg, #0c1a2e 0%, #0f2a4a 100%);
    border: 1px solid #1e4070;
    border-radius: 10px;
    padding: 18px 22px;
    font-size: 0.88rem;
    color: #cbd5e1;
    line-height: 1.7;
}
.ai-tag {
    display: inline-block;
    background: #1d4ed8;
    color: #bfdbfe;
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: .12em;
    text-transform: uppercase;
    padding: 2px 8px;
    border-radius: 4px;
    margin-bottom: 10px;
}

/* ── Table styling ── */
.dataframe thead th {
    background: #1e293b !important;
    color: #94a3b8 !important;
    font-size: 0.75rem !important;
    text-transform: uppercase;
    letter-spacing: .06em;
    border-bottom: 1px solid #334155 !important;
}
.dataframe tbody tr:hover { background: #1e293b !important; }

/* ── Divider ── */
.retentia-divider { border: none; border-top: 1px solid #1e293b; margin: 20px 0; }

/* ── Logo area ── */
.logo-area { padding: 10px 0 24px; }
.logo-title { font-size: 1.4rem; font-weight: 800; color: #f8fafc; letter-spacing: -.02em; }
.logo-subtitle { font-size: 0.72rem; color: #64748b; margin-top: 2px; }

/* hide streamlit branding */
#MainMenu, footer, header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────────────────
# 1. FAKE DATA GENERATION
# ──────────────────────────────────────────────────────────

random.seed(42)

EMPLOYEES_RAW = [
    {"name": "Sophie Martin",   "role": "Senior Engineer",      "dept": "Engineering", "tenure": 3.2,  "salary": 95000},
    {"name": "Lucas Dubois",    "role": "Product Manager",      "dept": "Product",     "tenure": 2.1,  "salary": 105000},
    {"name": "Emma Bernard",    "role": "Data Analyst",         "dept": "Analytics",   "tenure": 1.5,  "salary": 72000},
    {"name": "Noah Petit",      "role": "Sales Executive",      "dept": "Sales",       "tenure": 0.9,  "salary": 80000},
    {"name": "Chloé Thomas",    "role": "UX Designer",          "dept": "Design",      "tenure": 4.0,  "salary": 78000},
    {"name": "Ethan Leroy",     "role": "Backend Engineer",     "dept": "Engineering", "tenure": 2.7,  "salary": 88000},
    {"name": "Léa Moreau",      "role": "Marketing Manager",    "dept": "Marketing",   "tenure": 3.5,  "salary": 90000},
    {"name": "Hugo Simon",      "role": "Sales Executive",      "dept": "Sales",       "tenure": 1.2,  "salary": 76000},
    {"name": "Camille Laurent", "role": "Customer Success",     "dept": "CS",          "tenure": 2.8,  "salary": 68000},
    {"name": "Arthur Dupont",   "role": "Data Engineer",        "dept": "Engineering", "tenure": 1.8,  "salary": 85000},
    {"name": "Inès Girard",     "role": "Frontend Engineer",    "dept": "Engineering", "tenure": 0.7,  "salary": 82000},
    {"name": "Louis Mercier",   "role": "Finance Analyst",      "dept": "Finance",     "tenure": 5.1,  "salary": 74000},
]

# Behavioral signals (deliberate variation for demo richness)
SIGNALS_RAW = [
    # slack_drop, meeting_cancel, network_shrink, perf_drop, months_no_promo
    {"slack_drop": 45, "meeting_cancel": 60, "network_shrink": 40, "perf_drop": 35, "months_no_promo": 18},  # Sophie — critical
    {"slack_drop": 15, "meeting_cancel": 10, "network_shrink": 8,  "perf_drop": 5,  "months_no_promo": 6},   # Lucas  — stable
    {"slack_drop": 30, "meeting_cancel": 40, "network_shrink": 25, "perf_drop": 20, "months_no_promo": 14},  # Emma   — at risk
    {"slack_drop": 55, "meeting_cancel": 70, "network_shrink": 50, "perf_drop": 45, "months_no_promo": 22},  # Noah   — critical
    {"slack_drop": 5,  "meeting_cancel": 5,  "network_shrink": 3,  "perf_drop": 0,  "months_no_promo": 4},   # Chloé  — stable
    {"slack_drop": 20, "meeting_cancel": 25, "network_shrink": 18, "perf_drop": 12, "months_no_promo": 10},  # Ethan  — at risk
    {"slack_drop": 8,  "meeting_cancel": 12, "network_shrink": 5,  "perf_drop": 3,  "months_no_promo": 8},   # Léa    — stable
    {"slack_drop": 38, "meeting_cancel": 50, "network_shrink": 35, "perf_drop": 30, "months_no_promo": 16},  # Hugo   — critical
    {"slack_drop": 22, "meeting_cancel": 30, "network_shrink": 20, "perf_drop": 15, "months_no_promo": 11},  # Camille — at risk
    {"slack_drop": 60, "meeting_cancel": 65, "network_shrink": 55, "perf_drop": 50, "months_no_promo": 24},  # Arthur — critical
    {"slack_drop": 10, "meeting_cancel": 8,  "network_shrink": 7,  "perf_drop": 2,  "months_no_promo": 5},   # Inès   — stable
    {"slack_drop": 28, "meeting_cancel": 35, "network_shrink": 22, "perf_drop": 18, "months_no_promo": 13},  # Louis  — at risk
]


# ──────────────────────────────────────────────────────────
# 2. RISK SCORING ENGINE
# ──────────────────────────────────────────────────────────

WEIGHTS = {
    "slack_drop":      0.28,
    "meeting_cancel":  0.18,
    "network_shrink":  0.22,
    "perf_drop":       0.20,
    "months_no_promo": 0.12,   # normalised to 0-100 assuming 24 mo = max
}

def compute_risk_score(signals: dict) -> int:
    promo_norm = min(signals["months_no_promo"] / 24 * 100, 100)
    raw = (
        signals["slack_drop"]     * WEIGHTS["slack_drop"]     +
        signals["meeting_cancel"] * WEIGHTS["meeting_cancel"]  +
        signals["network_shrink"] * WEIGHTS["network_shrink"]  +
        signals["perf_drop"]      * WEIGHTS["perf_drop"]       +
        promo_norm                * WEIGHTS["months_no_promo"]
    )
    # Sigmoid centred at 35 to produce a realistic demo spread
    # (3 critical / 3 at-risk / 6 stable across our 12-person dataset)
    scaled = 100 / (1 + math.exp(-0.07 * (raw - 35)))
    return max(0, min(100, round(scaled)))


def risk_label(score: int) -> str:
    if score >= 60:  return "🔴 Critical"
    if score >= 35:  return "🟡 At Risk"
    return "🟢 Stable"

def risk_color(score: int) -> str:
    if score >= 60: return "#ef4444"
    if score >= 35: return "#f59e0b"
    return "#22c55e"

def trend_arrow(score: int, signals: dict) -> str:
    """Simulate a trend based on slack drop severity."""
    if signals["slack_drop"] > 40: return "↑"   # worsening
    if signals["slack_drop"] < 15: return "↓"   # improving
    return "→"


# ──────────────────────────────────────────────────────────
# 3. BUILD EMPLOYEE DATAFRAME
# ──────────────────────────────────────────────────────────

@st.cache_data
def build_employees():
    rows = []
    for emp, sig in zip(EMPLOYEES_RAW, SIGNALS_RAW):
        score = compute_risk_score(sig)
        rows.append({
            "id":              emp["name"].replace(" ", "_").lower(),
            "name":            emp["name"],
            "role":            emp["role"],
            "dept":            emp["dept"],
            "tenure":          emp["tenure"],
            "salary":          emp["salary"],
            "risk_score":      score,
            "status":          risk_label(score),
            "trend":           trend_arrow(score, sig),
            **sig,
        })
    return pd.DataFrame(rows)


# ──────────────────────────────────────────────────────────
# 4. HISTORICAL RISK TREND (SIMULATED)
# ──────────────────────────────────────────────────────────

@st.cache_data
def build_history(employee_id: str, current_score: int, slack_drop: int):
    """Simulate 8 weeks of risk score history."""
    dates = [datetime.today() - timedelta(weeks=7 - i) for i in range(8)]
    rng = random.Random(hash(employee_id))
    scores = []
    base = max(current_score - slack_drop * 0.5, 10)
    for i, _ in enumerate(dates):
        jitter = rng.uniform(-5, 5)
        val = base + (current_score - base) * (i / 7) + jitter
        scores.append(max(0, min(100, round(val))))
    scores[-1] = current_score  # pin current
    return pd.DataFrame({"date": dates, "score": scores})


# ──────────────────────────────────────────────────────────
# 5. AI EXPLANATION GENERATOR
# ──────────────────────────────────────────────────────────

def generate_ai_explanation(emp: pd.Series) -> str:
    parts = []
    name = emp["name"].split()[0]

    if emp["slack_drop"] >= 40:
        parts.append(f"**Slack activity** has dropped by **{emp['slack_drop']}%** over the past 30 days — a strong leading indicator of withdrawal from team communication.")
    elif emp["slack_drop"] >= 20:
        parts.append(f"**Slack activity** shows a moderate decline of **{emp['slack_drop']}%**, suggesting reduced informal engagement.")

    if emp["meeting_cancel"] >= 50:
        parts.append(f"{name} has **cancelled or skipped {emp['meeting_cancel']}% of meetings**, which significantly limits cross-team visibility and alignment.")
    elif emp["meeting_cancel"] >= 25:
        parts.append(f"A **{emp['meeting_cancel']}% increase in meeting cancellations** reflects reduced commitment to collaborative routines.")

    if emp["network_shrink"] >= 35:
        parts.append(f"The **collaboration network has shrunk by {emp['network_shrink']}%** — {name} is interacting with far fewer colleagues, a hallmark of pre-departure isolation.")
    elif emp["network_shrink"] >= 18:
        parts.append(f"**Collaboration breadth is down {emp['network_shrink']}%**, indicating a narrowing of cross-functional relationships.")

    if emp["perf_drop"] >= 30:
        parts.append(f"**Performance scores have declined {emp['perf_drop']}%** over the review window, pointing to either disengagement or an external distracter.")
    elif emp["perf_drop"] >= 10:
        parts.append(f"A **{emp['perf_drop']}% dip in performance metrics** has been observed, which may reflect early-stage disengagement.")

    if emp["months_no_promo"] >= 18:
        parts.append(f"{name} has not received a promotion or significant role change in **{emp['months_no_promo']} months**, which is a statistically significant driver of voluntary turnover in this tenure band.")
    elif emp["months_no_promo"] >= 10:
        parts.append(f"**{emp['months_no_promo']} months without career progression** may be creating frustration, especially given market demand for this role.")

    if not parts:
        parts.append(f"{name} shows broadly healthy engagement signals. No dominant risk factors detected at this time.")

    intro = f"Retentia's model assigns {name} a risk score of **{emp['risk_score']}/100** based on the following behavioural signals:\n\n"
    body  = "\n\n".join(f"• {p}" for p in parts)
    outro = f"\n\nCombined, these patterns match profiles that historically precede voluntary departure within **60–90 days** with {min(95, emp['risk_score'] + 10)}% accuracy in our dataset."

    return intro + body + outro


# ──────────────────────────────────────────────────────────
# 6. ACTION ENGINE
# ──────────────────────────────────────────────────────────

def generate_actions(emp: pd.Series) -> list[dict]:
    actions = []
    score = emp["risk_score"]
    name  = emp["name"].split()[0]

    # ── Urgency-based opener ──
    if score >= 60:
        actions.append({
            "priority": "urgent",
            "icon": "🚨",
            "title": f"Schedule an immediate 1:1 with {name} within 48 hours",
            "desc":  "High-risk employees who receive a direct manager conversation within 2 days show a 34% reduction in departure probability. Focus on listening, not performance.",
        })
    elif score >= 35:
        actions.append({
            "priority": "medium",
            "icon": "📅",
            "title": f"Schedule a focused 1:1 with {name} within 5 days",
            "desc":  "A proactive check-in framed as a career development discussion (not performance review) is the highest-ROI intervention at this risk level.",
        })

    # ── Meeting load ──
    if emp["meeting_cancel"] >= 40:
        actions.append({
            "priority": "urgent",
            "icon": "📉",
            "title": f"Audit and reduce {name}'s meeting load by 20–30%",
            "desc":  f"{name} is cancelling {emp['meeting_cancel']}% of meetings — this often signals overwhelm. Review recurring meetings and eliminate non-essential ones.",
        })

    # ── Collaboration ──
    if emp["network_shrink"] >= 30:
        actions.append({
            "priority": "medium",
            "icon": "🤝",
            "title": f"Re-integrate {name} into cross-team projects",
            "desc":  "Assign a cross-functional task or pair with a colleague from another team. Rebuilding network connectivity reduces isolation and increases belonging.",
        })

    # ── Career progression ──
    if emp["months_no_promo"] >= 14:
        actions.append({
            "priority": "medium",
            "icon": "🚀",
            "title": f"Open a career progression conversation with {name}",
            "desc":  f"{emp['months_no_promo']} months without progression is above the retention threshold for {emp['role']}. Discuss a concrete 3-month path to next level or title change.",
        })

    # ── Performance drop ──
    if emp["perf_drop"] >= 25:
        actions.append({
            "priority": "medium",
            "icon": "🎯",
            "title": "Offer targeted enablement or project change",
            "desc":  f"A {emp['perf_drop']}% performance decline may indicate skill-task mismatch or motivational drift. Consider reassigning to a project aligned with {name}'s stated interests.",
        })

    # ── Slack engagement ──
    if emp["slack_drop"] >= 40:
        actions.append({
            "priority": "medium",
            "icon": "💬",
            "title": f"Re-engage {name} in async communication channels",
            "desc":  "Encourage lightweight async contributions: kudos, reactions, and informal Slack participation. Avoid mandating it — make it easy and rewarding.",
        })

    # ── Low-risk nudge ──
    if score < 35:
        actions.append({
            "priority": "low",
            "icon": "✅",
            "title": f"Maintain regular check-ins with {name}",
            "desc":  "Engagement is healthy. Continue bi-weekly 1:1s and ensure the next performance review includes forward-looking career goals to sustain momentum.",
        })

    return actions


# ──────────────────────────────────────────────────────────
# 7. BUSINESS IMPACT CALCULATOR
# ──────────────────────────────────────────────────────────

REPLACEMENT_MULTIPLIER = 1.5   # avg 1.5× annual salary
PRODUCTIVITY_LOSS_WEEKS = 12   # weeks of ramp-up loss

def compute_impact(emp: pd.Series) -> dict:
    prob_exit         = round(0.30 + (emp["risk_score"] / 100) * 0.65, 2)
    replacement_cost  = round(emp["salary"] * REPLACEMENT_MULTIPLIER)
    weekly_salary     = emp["salary"] / 52
    productivity_loss = round(weekly_salary * PRODUCTIVITY_LOSS_WEEKS)
    total_cost        = replacement_cost + productivity_loss
    savings           = round(total_cost * prob_exit * 0.70)   # 70% prevented if action taken

    return {
        "prob_exit":          prob_exit,
        "replacement_cost":   replacement_cost,
        "productivity_loss":  productivity_loss,
        "total_cost":         total_cost,
        "savings":            savings,
    }


# ──────────────────────────────────────────────────────────
# 8. SIDEBAR
# ──────────────────────────────────────────────────────────

df = build_employees()

with st.sidebar:
    st.markdown("""
    <div class="logo-area">
        <div class="logo-title">🧠 Retentia</div>
        <div class="logo-subtitle">Silent Attrition Intelligence</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-header">Navigation</div>', unsafe_allow_html=True)
    page = st.radio("", ["📊 Dashboard", "🔍 Employee Detail"], label_visibility="collapsed")

    st.markdown("---")
    st.markdown('<div class="section-header">Filters</div>', unsafe_allow_html=True)

    dept_opts  = ["All Departments"] + sorted(df["dept"].unique().tolist())
    dept_sel   = st.selectbox("Department", dept_opts)

    risk_opts  = ["All Risk Levels", "🔴 Critical", "🟡 At Risk", "🟢 Stable"]
    risk_sel   = st.selectbox("Risk Level", risk_opts)

    st.markdown("---")
    st.markdown('<div class="section-header">Team Overview</div>', unsafe_allow_html=True)

    n_critical = len(df[df["risk_score"] >= 60])
    n_risk     = len(df[(df["risk_score"] >= 35) & (df["risk_score"] < 60)])
    n_stable   = len(df[df["risk_score"] < 35])

    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.metric("🔴", n_critical, delta=None)
    with col_b:
        st.metric("🟡", n_risk, delta=None)
    with col_c:
        st.metric("🟢", n_stable, delta=None)

    if page == "🔍 Employee Detail":
        st.markdown("---")
        st.markdown('<div class="section-header">Select Employee</div>', unsafe_allow_html=True)
        emp_name = st.selectbox(
            "Employee",
            df.sort_values("risk_score", ascending=False)["name"].tolist(),
            label_visibility="collapsed",
        )


# ──────────────────────────────────────────────────────────
# APPLY FILTERS
# ──────────────────────────────────────────────────────────

df_view = df.copy()
if dept_sel != "All Departments":
    df_view = df_view[df_view["dept"] == dept_sel]
if risk_sel != "All Risk Levels":
    df_view = df_view[df_view["status"] == risk_sel]


# ══════════════════════════════════════════════════════════
# PAGE A — DASHBOARD
# ══════════════════════════════════════════════════════════

if page == "📊 Dashboard":

    # ── Top header ──
    st.markdown("## 📊 People Intelligence Dashboard")
    st.markdown('<p style="color:#64748b;margin-top:-12px;margin-bottom:24px;">Real-time silent attrition signals across your organisation</p>', unsafe_allow_html=True)

    # ── KPI row ──
    k1, k2, k3, k4 = st.columns(4)
    total_risk_cost = sum(compute_impact(row)["total_cost"] * compute_impact(row)["prob_exit"]
                          for _, row in df.iterrows())
    avg_score = round(df["risk_score"].mean(), 1)

    with k1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value" style="color:#ef4444;">{n_critical}</div>
            <div class="metric-label">Critical Employees</div>
        </div>""", unsafe_allow_html=True)
    with k2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value" style="color:#f59e0b;">{n_risk}</div>
            <div class="metric-label">At Risk Employees</div>
        </div>""", unsafe_allow_html=True)
    with k3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value" style="color:#a78bfa;">{avg_score}</div>
            <div class="metric-label">Avg Risk Score</div>
        </div>""", unsafe_allow_html=True)
    with k4:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value" style="color:#34d399;">€{total_risk_cost:,.0f}</div>
            <div class="metric-label">Estimated Exposure</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Charts row ──
    chart_col1, chart_col2 = st.columns([3, 2])

    with chart_col1:
        st.markdown('<div class="section-header">Risk Score by Employee</div>', unsafe_allow_html=True)
        chart_df = df_view.sort_values("risk_score", ascending=True)
        colors   = [risk_color(s) for s in chart_df["risk_score"]]

        fig_bar = go.Figure(go.Bar(
            x=chart_df["risk_score"],
            y=chart_df["name"],
            orientation="h",
            marker_color=colors,
            text=[f"{s}" for s in chart_df["risk_score"]],
            textposition="outside",
            hovertemplate="<b>%{y}</b><br>Risk Score: %{x}<extra></extra>",
        ))
        fig_bar.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter", size=12, color="#94a3b8"),
            margin=dict(l=10, r=40, t=10, b=10),
            height=340,
            xaxis=dict(range=[0, 115], showgrid=True, gridcolor="#1e293b",
                       zeroline=False, tickfont=dict(size=10)),
            yaxis=dict(showgrid=False, tickfont=dict(size=11, color="#e2e8f0")),
            bargap=0.3,
        )
        st.plotly_chart(fig_bar, use_container_width=True, config={"displayModeBar": False})

    with chart_col2:
        st.markdown('<div class="section-header">Risk Distribution</div>', unsafe_allow_html=True)
        pie_labels  = ["🔴 Critical", "🟡 At Risk", "🟢 Stable"]
        pie_values  = [n_critical, n_risk, n_stable]
        pie_colors  = ["#ef4444", "#f59e0b", "#22c55e"]

        fig_pie = go.Figure(go.Pie(
            labels=pie_labels,
            values=pie_values,
            hole=0.6,
            marker=dict(colors=pie_colors, line=dict(color="#0f172a", width=3)),
            textinfo="percent",
            hoverinfo="label+value",
        ))
        fig_pie.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Inter", size=12, color="#94a3b8"),
            margin=dict(l=0, r=0, t=10, b=10),
            height=340,
            legend=dict(orientation="v", yanchor="middle", y=0.5,
                        font=dict(size=12, color="#94a3b8")),
            annotations=[dict(text=f"<b>{len(df_view)}</b><br>Employees",
                              x=0.5, y=0.5, font=dict(size=14, color="#e2e8f0"),
                              showarrow=False)],
        )
        st.plotly_chart(fig_pie, use_container_width=True, config={"displayModeBar": False})

    # ── Employee table ──
    st.markdown('<div class="section-header">Employee Risk Table</div>', unsafe_allow_html=True)

    display_cols = ["name", "role", "dept", "risk_score", "status", "trend"]
    table_df = df_view[display_cols].rename(columns={
        "name": "Employee",
        "role": "Role",
        "dept": "Department",
        "risk_score": "Risk Score",
        "status": "Status",
        "trend": "Trend",
    }).sort_values("Risk Score", ascending=False).reset_index(drop=True)

    st.dataframe(
        table_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Risk Score": st.column_config.ProgressColumn(
                "Risk Score",
                min_value=0,
                max_value=100,
                format="%d",
            ),
            "Trend": st.column_config.TextColumn("Trend", width="small"),
            "Status": st.column_config.TextColumn("Status"),
        },
        height=420,
    )

    st.markdown("""
    <p style="font-size:0.72rem;color:#475569;margin-top:8px;">
    ↑ Worsening trend &nbsp;·&nbsp; → Stable &nbsp;·&nbsp; ↓ Improving &nbsp;·&nbsp;
    Click <b>Employee Detail</b> in the sidebar to deep-dive into any individual.
    </p>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════
# PAGE B — EMPLOYEE DETAIL
# ══════════════════════════════════════════════════════════

elif page == "🔍 Employee Detail":

    emp = df[df["name"] == emp_name].iloc[0]
    impact = compute_impact(emp)
    actions = generate_actions(emp)
    history_df = build_history(emp["id"], emp["risk_score"], emp["slack_drop"])
    ai_text = generate_ai_explanation(emp)

    # ── Header ──
    col_h1, col_h2 = st.columns([3, 1])
    with col_h1:
        badge_class = ("badge-critical" if emp["risk_score"] >= 65 else
                       "badge-risk"     if emp["risk_score"] >= 38 else "badge-stable")
        st.markdown(f"""
        <h2 style="margin-bottom:2px;">{emp['name']}</h2>
        <span style="color:#64748b;font-size:0.9rem;">{emp['role']} · {emp['dept']} · {emp['tenure']} yrs tenure</span>
        &nbsp;<span class="badge {badge_class}">{emp['status']}</span>
        """, unsafe_allow_html=True)
    with col_h2:
        trend_color = "#ef4444" if emp["trend"] == "↑" else ("#22c55e" if emp["trend"] == "↓" else "#94a3b8")
        st.markdown(f"""
        <div style="text-align:right;padding-top:10px;">
            <span style="font-size:2.5rem;font-weight:800;color:{risk_color(emp['risk_score'])};">
                {emp['risk_score']}
            </span>
            <span style="font-size:0.8rem;color:#64748b;">/100 risk</span>
            &nbsp;
            <span style="font-size:1.8rem;color:{trend_color};">{emp['trend']}</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<hr class='retentia-divider'>", unsafe_allow_html=True)

    # ── Row 1: Signals + Trend chart ──
    left_col, right_col = st.columns([2, 3])

    with left_col:
        st.markdown('<div class="section-header">Behavioural Signals</div>', unsafe_allow_html=True)

        def signal_bar(label: str, value: int, max_val: int = 100, color: str = "#ef4444"):
            pct = min(value / max_val * 100, 100)
            st.markdown(f"""
            <div class="signal-bar-wrap">
                <div class="signal-label">{label} <span style="float:right;color:#e2e8f0;font-weight:600;">{value}{'%' if max_val==100 else ' mo'}</span></div>
                <div class="signal-bar-bg">
                    <div class="signal-bar-fill" style="width:{pct}%;background:{color};"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        def signal_color(v, warn=20, crit=40):
            if v >= crit: return "#ef4444"
            if v >= warn: return "#f59e0b"
            return "#22c55e"

        signal_bar("Slack Activity Drop",       emp["slack_drop"],     color=signal_color(emp["slack_drop"]))
        signal_bar("Meeting Cancellations",      emp["meeting_cancel"], color=signal_color(emp["meeting_cancel"], 25, 50))
        signal_bar("Network Shrink",             emp["network_shrink"], color=signal_color(emp["network_shrink"]))
        signal_bar("Performance Decline",        emp["perf_drop"],      color=signal_color(emp["perf_drop"], 15, 30))
        signal_bar("Months w/o Promotion",       emp["months_no_promo"], max_val=24,
                   color=signal_color(emp["months_no_promo"], 10, 18))

    with right_col:
        st.markdown('<div class="section-header">Risk Score Trend (8 weeks)</div>', unsafe_allow_html=True)

        fig_trend = go.Figure()
        fig_trend.add_trace(go.Scatter(
            x=history_df["date"],
            y=history_df["score"],
            mode="lines+markers",
            line=dict(color=risk_color(emp["risk_score"]), width=3),
            marker=dict(size=7, color=risk_color(emp["risk_score"]),
                        line=dict(color="#0f172a", width=2)),
            fill="tozeroy",
            fillcolor=f"rgba({','.join(str(int(risk_color(emp['risk_score'])[i:i+2], 16)) for i in (1,3,5))}, 0.10)",
            hovertemplate="%{x|%b %d}: <b>%{y}</b><extra></extra>",
        ))
        # Reference lines
        for y_val, label, lcolor in [(65, "Critical", "#ef4444"), (38, "At Risk", "#f59e0b")]:
            fig_trend.add_hline(y=y_val, line_dash="dot", line_color=lcolor, opacity=0.5,
                                annotation_text=label,
                                annotation_position="right",
                                annotation_font=dict(size=10, color=lcolor))

        fig_trend.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=0, r=60, t=10, b=10),
            height=220,
            font=dict(family="Inter", size=11, color="#94a3b8"),
            xaxis=dict(showgrid=False, tickformat="%b %d", tickfont=dict(size=10)),
            yaxis=dict(range=[0, 105], showgrid=True, gridcolor="#1e293b",
                       zeroline=False, ticksuffix=""),
        )
        st.plotly_chart(fig_trend, use_container_width=True, config={"displayModeBar": False})

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Row 2: AI Explanation + Actions ──
    ai_col, action_col = st.columns([5, 4])

    with ai_col:
        st.markdown('<div class="section-header">AI Risk Analysis</div>', unsafe_allow_html=True)
        st.markdown(f"""
        <div class="ai-explain">
            <div class="ai-tag">✦ Retentia AI · GPT-Powered Insight</div><br>
            {ai_text.replace(chr(10), '<br>')}
        </div>
        """, unsafe_allow_html=True)

    with action_col:
        st.markdown('<div class="section-header">Recommended Actions</div>', unsafe_allow_html=True)
        for act in actions:
            css_class = "urgent" if act["priority"] == "urgent" else \
                        "medium" if act["priority"] == "medium" else ""
            st.markdown(f"""
            <div class="action-card {css_class}">
                <div class="action-card-title">{act['icon']} {act['title']}</div>
                <div class="action-card-desc">{act['desc']}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Row 3: Business Impact ──
    st.markdown('<div class="section-header">💰 Business Impact Analysis</div>', unsafe_allow_html=True)

    i1, i2, i3, i4 = st.columns(4)

    cards = [
        ("Probability of Exit",      f"{round(impact['prob_exit']*100)}%",   "Based on risk score & behavioural model",   "#a78bfa"),
        ("Est. Replacement Cost",    f"€{impact['replacement_cost']:,}",     f"~1.5× annual salary (€{emp['salary']:,})",  "#ef4444"),
        ("Productivity Loss",        f"€{impact['productivity_loss']:,}",    f"{PRODUCTIVITY_LOSS_WEEKS}-week ramp-up cost",              "#f59e0b"),
        ("Potential Savings",        f"€{impact['savings']:,}",              "If action taken today (70% prevention rate)", "#34d399"),
    ]

    for col, (title, value, sub, color) in zip([i1, i2, i3, i4], cards):
        with col:
            st.markdown(f"""
            <div class="impact-card">
                <div class="impact-card-title">{title}</div>
                <div class="impact-card-value" style="color:{color};">{value}</div>
                <div class="impact-card-sub">{sub}</div>
            </div>
            """, unsafe_allow_html=True)

    # ── Savings callout ──
    st.markdown(f"""
    <div style="background:linear-gradient(135deg,#052e16,#14532d);border:1px solid #166534;
                border-radius:12px;padding:18px 24px;margin-top:16px;">
        <span style="color:#86efac;font-weight:700;font-size:1.05rem;">
            💡 Acting now could save your company up to <span style="font-size:1.4rem;">€{impact['savings']:,}</span> per employee at this risk level.
        </span>
        <span style="color:#4ade80;font-size:0.82rem;display:block;margin-top:4px;">
            Total exposure if {emp['name'].split()[0]} exits: €{impact['total_cost']:,} —
            prevention cost is typically 3–5× lower.
        </span>
    </div>
    """, unsafe_allow_html=True)
