from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from data_utils import AGE_GROUP_ORDER, filter_transactions, get_dashboard_metrics, load_edupro_data

APP_DIR = Path(__file__).resolve().parent
PROJECT_DIR = APP_DIR.parent if APP_DIR.name == "dashboard" else APP_DIR
DEFAULT_WORKBOOK = PROJECT_DIR / "dataset" / "EduPro_Online_Platform.xlsx"

st.set_page_config(
    page_title="EduPro | Learner Intelligence",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Black / charcoal dashboard styling.
st.markdown(
    """
    <style>
    :root { color-scheme: dark; }
    .stApp {
        background: radial-gradient(ellipse at 14% 0%, #121b2a 0%, #080b12 42%, #06080d 100%);
        color: #eef2f7;
    }
    [data-testid="stHeader"] { background: rgba(7, 10, 16, 0.88); }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0e1420 0%, #090d15 100%);
        border-right: 1px solid #222d3d;
    }
    [data-testid="stSidebar"] * { color: #d7deea; }
    h1, h2, h3 { color: #f7f9fc !important; letter-spacing: -0.025em; }
    p, label, .stMarkdown { color: #c5cfdd; }
    .hero {
        padding: 1.3rem 1.5rem 1.2rem 1.5rem;
        border: 1px solid #263247;
        border-radius: 18px;
        background: linear-gradient(115deg, rgba(20,31,49,.96), rgba(11,17,28,.96));
        margin-bottom: 1.2rem;
        box-shadow: 0 12px 36px rgba(0,0,0,.20);
    }
    .eyebrow { color: #7db4ff; font-size: .76rem; font-weight: 800; letter-spacing: .16em; }
    .hero-title { font-size: 2.15rem; line-height: 1.1; font-weight: 850; color: #f8fafc; margin: .35rem 0; }
    .hero-subtitle { color: #9eacc0; font-size: .98rem; margin-bottom: 0; }
    [data-testid="stMetric"] {
        background: linear-gradient(145deg, #121a28, #0e1420);
        border: 1px solid #273348;
        border-radius: 15px;
        padding: 14px 16px;
        box-shadow: 0 8px 24px rgba(0,0,0,.13);
    }
    [data-testid="stMetricLabel"] { color: #9cacc1 !important; }
    [data-testid="stMetricValue"] { color: #f4f7fb !important; }
    div[data-baseweb="select"] > div, div[data-baseweb="input"] > div {
        background: #111927; border-color: #2b374b; color: #eef2f7;
    }
    .section-note {
        color: #91a0b5; font-size: .88rem; margin-top: -.4rem; margin-bottom: .8rem;
    }
    .insight-card {
        border: 1px solid #263247; border-radius: 14px; padding: 1rem 1.1rem;
        background: #101724; min-height: 110px;
    }
    .insight-label { color: #8ea0b8; font-size: .76rem; text-transform: uppercase; letter-spacing: .1em; font-weight: 700; }
    .insight-text { color: #e6ebf3; font-size: .98rem; margin-top: .35rem; }
    div[data-testid="stDataFrame"] { border: 1px solid #29364a; border-radius: 12px; overflow: hidden; }
    .stTabs [data-baseweb="tab-list"] { gap: .4rem; }
    .stTabs [data-baseweb="tab"] { background: #0e1521; border-radius: 10px 10px 0 0; color: #aebbd0; }
    .stTabs [aria-selected="true"] { background: #18263a !important; color: #ffffff !important; }
    hr { border-color: #263247; }
    footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

CHART_TEMPLATE = "plotly_dark"
CHART_LAYOUT = {
    "template": CHART_TEMPLATE,
    "paper_bgcolor": "rgba(0,0,0,0)",
    "plot_bgcolor": "rgba(0,0,0,0)",
    "font": {"color": "#d8e0eb", "family": "Inter, sans-serif"},
    "margin": {"l": 12, "r": 12, "t": 48, "b": 12},
    "legend": {"bgcolor": "rgba(0,0,0,0)"},
}


def style_chart(fig, height: int = 360):
    fig.update_layout(**CHART_LAYOUT, height=height)
    fig.update_xaxes(showgrid=False, linecolor="#29364a", zerolinecolor="#29364a")
    fig.update_yaxes(gridcolor="#202b3b", zerolinecolor="#29364a")
    return fig


@st.cache_data(show_spinner=False)
def load_cached_workbook(file_bytes: bytes):
    return load_edupro_data(file_bytes)


def format_number(value: float | int) -> str:
    return f"{value:,.0f}"


def show_empty_state():
    st.warning("No records match the selected filters. Widen or reset the filters to see the dashboard.")

def reset_filter_state():
    for key in ["filter_age_groups", "filter_genders", "filter_categories", "filter_levels"]:
        st.session_state.pop(key, None)


# Header
st.markdown(
    """
    <div class="hero">
      <div class="eyebrow">EDUPRO • LEARNER INTELLIGENCE</div>
      <div class="hero-title">Learner Demographics &amp; Course Enrollment</div>
      <p class="hero-subtitle">Explore who enrolls, which courses they choose, and how enrollment patterns differ across learner segments.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Load the bundled dataset by default; allow workbook replacement through upload.
with st.sidebar:
    st.markdown("## Dashboard Controls")
    st.caption("Filter all dashboard modules")
    uploaded_file = st.file_uploader("Upload EduPro Excel workbook", type=["xlsx"], help="Upload a workbook with Users, Teachers, Courses and Transactions sheets.")

    if uploaded_file is not None:
        source_bytes = uploaded_file.getvalue()
        source_label = uploaded_file.name
    elif DEFAULT_WORKBOOK.exists():
        source_bytes = DEFAULT_WORKBOOK.read_bytes()
        source_label = DEFAULT_WORKBOOK.name
    else:
        source_bytes = None
        source_label = ""

if source_bytes is None:
    st.error("The EduPro workbook was not found. Upload the Excel workbook using the sidebar.")
    st.stop()

try:
    with st.spinner("Loading and validating EduPro data..."):
        sheets, integrated, audit = load_cached_workbook(source_bytes)
except Exception as exc:
    st.error(f"Unable to load this workbook: {exc}")
    st.stop()

# Sidebar filters
with st.sidebar:
    st.markdown("### Learner filters")
    age_options = [g for g in AGE_GROUP_ORDER if g in set(sheets["Users"]["AgeGroup"].dropna().astype(str))]
    gender_options = sorted(sheets["Users"]["Gender"].dropna().astype(str).unique().tolist())
    selected_ages = st.multiselect("Age group", age_options, default=age_options, key="filter_age_groups")
    selected_genders = st.multiselect("Gender", gender_options, default=gender_options, key="filter_genders")

    st.markdown("### Course filters")
    category_options = sorted(sheets["Courses"]["CourseCategory"].dropna().astype(str).unique().tolist())
    level_order = ["Beginner", "Intermediate", "Advanced"]
    existing_levels = [v for v in level_order if v in sheets["Courses"]["CourseLevel"].dropna().astype(str).unique()]
    selected_categories = st.multiselect("Course category", category_options, default=category_options, key="filter_categories")
    selected_levels = st.multiselect("Course level", existing_levels, default=existing_levels, key="filter_levels")

    st.button("Reset all filters", use_container_width=True, on_click=reset_filter_state)
    st.divider()
    st.caption(f"Data source: {source_label}")
    st.caption("Age bands: Under 18, 18–25, 26–35, 36–45, 46+")

filtered = filter_transactions(
    integrated,
    age_groups=selected_ages,
    genders=selected_genders,
    categories=selected_categories,
    levels=selected_levels,
)

if filtered.empty:
    show_empty_state()
    st.stop()

metrics = get_dashboard_metrics(filtered)

# KPI row
kpi_cols = st.columns(4)
kpi_cols[0].metric("Total enrollments", format_number(metrics["enrollments"]))
kpi_cols[1].metric("Unique learners", format_number(metrics["learners"]))
kpi_cols[2].metric("Courses represented", format_number(metrics["courses"]))
kpi_cols[3].metric("Avg. enrollments / learner", f"{metrics['avg_enrollments']:.2f}")
amount_cols = st.columns(2)
amount_cols[0].metric("Recorded transaction amount", f"{metrics['recorded_amount']:,.2f}")
amount_cols[1].metric("Paid enrollments", format_number(metrics["paid_enrollments"]))
st.caption("Recorded amount is shown in workbook units; the source does not specify a currency. Enrollment counts are not a measure of lesson activity or course completion.")
st.divider()

# Dashboard pages
tab_overview, tab_demographics, tab_preferences, tab_quality = st.tabs(
    ["Overview", "Learner Demographics", "Course Preferences", "Data Quality"]
)

with tab_overview:
    st.subheader("Platform overview")
    st.markdown('<p class="section-note">A high-level view of the selected learner and course segments.</p>', unsafe_allow_html=True)
    left, right = st.columns([1.05, 1.45])

    age_counts = filtered.groupby("AgeGroup", observed=False).agg(
        Learners=("UserID", "nunique"), Enrollments=("TransactionID", "count")
    ).reindex(AGE_GROUP_ORDER).fillna(0).reset_index()
    age_long = age_counts.melt(id_vars="AgeGroup", value_vars=["Learners", "Enrollments"], var_name="Measure", value_name="Count")
    with left:
        fig = px.bar(age_long, x="AgeGroup", y="Count", color="Measure", barmode="group", title="Age-wise enrollment and learner count", color_discrete_sequence=["#60a5fa", "#a78bfa"])
        st.plotly_chart(style_chart(fig), use_container_width=True)
    with right:
        category_counts = filtered.groupby("CourseCategory", as_index=False).agg(Enrollments=("TransactionID", "count")).sort_values("Enrollments", ascending=True)
        fig = px.bar(category_counts, x="Enrollments", y="CourseCategory", orientation="h", title="Course category popularity", color="Enrollments", color_continuous_scale=[[0, "#25344c"], [1, "#60a5fa"]])
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(style_chart(fig, height=420), use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        level_counts = filtered.groupby("CourseLevel", as_index=False).agg(Enrollments=("TransactionID", "count"))
        fig = px.pie(level_counts, names="CourseLevel", values="Enrollments", hole=.62, title="Enrollment mix by course level", color="CourseLevel", color_discrete_map={"Beginner": "#60a5fa", "Intermediate": "#a78bfa", "Advanced": "#34d399"})
        st.plotly_chart(style_chart(fig, height=340), use_container_width=True)
    with c2:
        gender_counts = filtered.groupby("Gender", as_index=False).agg(Enrollments=("TransactionID", "count"))
        fig = px.pie(gender_counts, names="Gender", values="Enrollments", hole=.62, title="Enrollment share by recorded gender", color="Gender", color_discrete_map={"Female": "#a78bfa", "Male": "#60a5fa"})
        st.plotly_chart(style_chart(fig, height=340), use_container_width=True)

with tab_demographics:
    st.subheader("Learner demographic overview")
    st.markdown('<p class="section-note">Demographic charts use learners represented in the filtered transaction records.</p>', unsafe_allow_html=True)
    demo_users = filtered[["UserID", "Age", "AgeGroup", "Gender"]].drop_duplicates("UserID")
    col1, col2 = st.columns(2)
    with col1:
        age_demo = demo_users.groupby("AgeGroup", observed=False).size().reindex(AGE_GROUP_ORDER, fill_value=0).rename("Learners").reset_index()
        fig = px.bar(age_demo, x="AgeGroup", y="Learners", title="Learner distribution by age group", color="Learners", color_continuous_scale=[[0, "#27354b"], [1, "#60a5fa"]])
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(style_chart(fig), use_container_width=True)
    with col2:
        gender_demo = demo_users.groupby("Gender", as_index=False).size().rename(columns={"size": "Learners"})
        fig = px.pie(gender_demo, names="Gender", values="Learners", hole=.58, title="Learner gender distribution", color="Gender", color_discrete_map={"Female": "#a78bfa", "Male": "#60a5fa"})
        st.plotly_chart(style_chart(fig), use_container_width=True)

    age_gender = demo_users.groupby(["AgeGroup", "Gender"], observed=False).size().reset_index(name="Learners")
    fig = px.bar(age_gender, x="AgeGroup", y="Learners", color="Gender", barmode="group", title="Gender distribution across age groups", color_discrete_sequence=["#60a5fa", "#a78bfa"])
    st.plotly_chart(style_chart(fig), use_container_width=True)

with tab_preferences:
    st.subheader("Gender-based course preference analysis")
    st.markdown('<p class="section-note">These charts compare recorded enrollment choices, not stated preferences or learning outcomes.</p>', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        gender_category = filtered.groupby(["CourseCategory", "Gender"], as_index=False).agg(Enrollments=("TransactionID", "count"))
        fig = px.bar(gender_category, x="CourseCategory", y="Enrollments", color="Gender", barmode="group", title="Course category enrollments by gender", color_discrete_sequence=["#60a5fa", "#a78bfa"])
        fig.update_xaxes(tickangle=-35)
        st.plotly_chart(style_chart(fig, height=430), use_container_width=True)
    with col2:
        gender_level = filtered.groupby(["CourseLevel", "Gender"], as_index=False).agg(Enrollments=("TransactionID", "count"))
        fig = px.bar(gender_level, x="CourseLevel", y="Enrollments", color="Gender", barmode="stack", title="Course-level mix by gender", color_discrete_sequence=["#60a5fa", "#a78bfa"])
        st.plotly_chart(style_chart(fig, height=430), use_container_width=True)

    age_category = filtered.groupby(["AgeGroup", "CourseCategory"], observed=False).size().reset_index(name="Enrollments")
    heat = age_category.pivot(index="AgeGroup", columns="CourseCategory", values="Enrollments").reindex(AGE_GROUP_ORDER).fillna(0)
    fig = px.imshow(heat, aspect="auto", color_continuous_scale=[[0, "#101724"], [.5, "#284b73"], [1, "#60a5fa"]], title="Age group × course category enrollment heatmap", labels={"x": "Course category", "y": "Age group", "color": "Enrollments"})
    fig.update_xaxes(tickangle=-35)
    st.plotly_chart(style_chart(fig, height=430), use_container_width=True)

    top_courses = filtered.groupby(["CourseName", "CourseCategory", "CourseLevel"], as_index=False).agg(
        Enrollments=("TransactionID", "count"),
        CourseRating=("CourseRating", "mean"),
    ).sort_values("Enrollments", ascending=False).head(10)
    st.markdown("#### Top 10 courses in the current selection")
    st.dataframe(top_courses, use_container_width=True, hide_index=True)

with tab_quality:
    st.subheader("Data quality and workbook profile")
    st.markdown('<p class="section-note">The dashboard joins transaction records to user, course and teacher dimensions.</p>', unsafe_allow_html=True)
    q1, q2, q3, q4 = st.columns(4)
    q1.metric("Integrated rows", format_number(audit["integrated_rows"]))
    q2.metric("Row count preserved", "Yes" if audit["row_count_preserved"] else "No")
    q3.metric("Unmatched references", format_number(sum(audit["unmatched_references"].values())))
    q4.metric("Duplicate primary keys", format_number(sum(audit["duplicate_keys"].values())))

    profile = pd.DataFrame([
        {"Sheet": name, "Populated rows": audit["sheet_rows"][name], "Columns": audit["sheet_columns"][name], "Missing cells": audit["null_cells"][name]}
        for name in ["Users", "Teachers", "Courses", "Transactions"]
    ])
    st.markdown("#### Workbook profile")
    st.dataframe(profile, use_container_width=True, hide_index=True)
    st.markdown("#### Referential integrity")
    ref_df = pd.DataFrame([{"Relationship": k, "Unmatched IDs": v} for k, v in audit["unmatched_references"].items()])
    st.dataframe(ref_df, use_container_width=True, hide_index=True)
    st.markdown("#### Duplicate key checks")
    dup_df = pd.DataFrame([{"Primary key": k, "Duplicate rows": v} for k, v in audit["duplicate_keys"].items()])
    st.dataframe(dup_df, use_container_width=True, hide_index=True)
    st.markdown("#### Filtered transaction preview")
    preview_columns = ["TransactionID", "TransactionDate", "UserID", "Age", "AgeGroup", "Gender", "CourseName", "CourseCategory", "CourseLevel", "CourseType", "Amount"]
    st.dataframe(filtered[preview_columns].head(100), use_container_width=True, hide_index=True)

st.divider()
st.caption("EduPro Learner Demographics & Course Enrollment Behavior Analysis • Built with Streamlit and Plotly • Dark theme")
