import pandas as pd
import streamlit as st
import datetime

# Page config MUST be the first Streamlit command in the file
st.set_page_config(
    page_title="Tech Layoffs Intelligence Dashboard",
    page_icon="📊",
    layout="wide"
)

# Page styling: padding, font, text sizing
st.markdown("""
    <style>
        button[kind="header"] {
            display: none;
        }

        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        .block-container {
            padding-top: 2rem;
        }

        .stMarkdown p {
            font-size: 19px;
            line-height: 1.7;
            color: #d8d8d8;
            font-family: 'Inter', sans-serif;
        }

        .stMarkdown li {
            font-size: 19px;
            line-height: 1.7;
            font-family: 'Inter', sans-serif;
        }
    </style>
""", unsafe_allow_html=True)


# --- Landing / intro section ---
st.title("📊 Tech Layoffs & Hiring Intelligence Dashboard")
st.markdown("""
Track layoffs, hiring trends, job market insights, and company workforce movements across the global tech industry.

**Data sources:**
- Layoff records: [layoffs.fyi](https://layoffs.fyi) tracker (2020–2026)
- Live hiring data: public Greenhouse job board APIs for companies confirmed to expose this data

**How to read it:** Scroll down for headline numbers, trend charts, and a
company-level "report card" comparing recent layoffs against current hiring activity.
""")

st.divider()

df = pd.read_csv("data/layoffs_clean.csv")

# Calculate KPI numbers (always based on the FULL dataset, not filtered)
total_layoffs = int(df['total_laid_off'].sum())
total_companies = df['company'].nunique()
total_industries = df['industry'].nunique()
total_events = len(df)

# ---------------------------------------------------------------
# SIDEBAR: KPI cards + filters (everything indented under here
# is part of the sidebar, nothing else)
# ---------------------------------------------------------------
with st.sidebar:

    st.markdown(
        '<div style="font-size: 28px; font-weight: 700; margin-bottom: 10px;">📌 Key Numbers</div>',
        unsafe_allow_html=True
    )

    kpi_style = """
        <div style="
            background-color: #e8703a;
            padding: 24px;
            border-radius: 8px;
            margin-bottom: 16px;
            text-align: center;
        ">
            <div style="font-size: 32px; font-weight: 700; color: white;">{value}</div>
            <div style="font-size: 16px; color: #fff3ec; margin-top: 4px;">{label}</div>
        </div>
    """

    st.markdown(kpi_style.format(value=f"{total_layoffs:,}", label="Total People Laid Off"), unsafe_allow_html=True)
    st.markdown(kpi_style.format(value=f"{total_companies:,}", label="Companies Tracked"), unsafe_allow_html=True)
    st.markdown(kpi_style.format(value=f"{total_industries:,}", label="Industries Covered"), unsafe_allow_html=True)
    st.markdown(kpi_style.format(value=f"{total_events:,}", label="Layoff Events Recorded"), unsafe_allow_html=True)

    st.divider()
    st.markdown(
        '<div style="font-size: 22px; font-weight: 700; margin-bottom: 10px;">🔍 Filters</div>',
        unsafe_allow_html=True
    )

    all_industries = sorted(df['industry'].dropna().unique())
    selected_industries = st.multiselect("Industry", options=all_industries, default=[])

    min_date = pd.to_datetime(df['date']).min()
    max_date = pd.to_datetime(df['date']).max()
    date_range = st.date_input("Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)

# ---------------------------------------------------------------
# Sidebar block is fully finished above this point.
# Everything below is back at the main page level (no indentation).
# ---------------------------------------------------------------

# Apply filters to a separate copy, so KPI numbers (above) stay based on the full dataset
filtered_df = df.copy()

if selected_industries:
    filtered_df = filtered_df[filtered_df['industry'].isin(selected_industries)]

if len(date_range) == 2:
    start_date, end_date = date_range
    filtered_df['date'] = pd.to_datetime(filtered_df['date'])
    filtered_df = filtered_df[
        (filtered_df['date'] >= pd.Timestamp(start_date)) &
        (filtered_df['date'] <= pd.Timestamp(end_date))
    ]

# --- Chart 1: Top companies ---
st.header("Top 10 Companies by Total Layoffs")
top_companies = filtered_df.groupby('company')['total_laid_off'].sum().sort_values(ascending=False).head(10)
st.bar_chart(top_companies, sort=False)
st.caption("Companies ranked by total reported layoffs across all recorded events. Adjust filters in the sidebar to narrow by industry or date range.")

# --- Chart 2: Monthly trend ---
st.header("Layoffs Over Time")
monthly_layoffs = filtered_df.groupby('month')['total_laid_off'].sum()
st.line_chart(monthly_layoffs)
st.caption("Monthly totals are dominated by a small number of large single-company announcements, so spikes reflect specific events more than a smooth market trend.")

# --- Chart 3: Industry breakdown ---
st.header("Top Industries by Total Layoffs")
industry_layoffs = filtered_df.groupby('industry')['total_laid_off'].sum().sort_values(ascending=False).head(10)
st.bar_chart(industry_layoffs, sort=False)
st.caption("Industries ranked by total layoffs recorded in the dataset. 'Other' reflects companies without a more specific industry tag in the source data.")


# --- Interactive bit: company search (always searches the FULL dataset) ---
st.header("Look up a specific company")
company_name = st.text_input("Type a company name (e.g. Amazon, Meta, Tesla):")

if company_name:
    matches = df[df['company'].str.contains(company_name, case=False, na=False)]
    if len(matches) > 0:
        st.write(f"Found {len(matches)} layoff event(s) for '{company_name}':")
        st.dataframe(matches[['company', 'date', 'total_laid_off', 'percentage_laid_off', 'industry', 'stage']])
    else:
        st.write("No matches found.")

# --- Phase 5: Layoffs vs. Current Hiring comparison ---
# (Note: this now runs unconditionally, every time the page loads,
#  not nested inside the company search above)
st.header("Laid Off vs. Still Hiring: A Closer Look")
st.write(
    "For a handful of companies confirmed to have public hiring data, "
    "here's how their layoff history compares to what they're hiring for right now."
)

comparison_df = pd.read_csv("data/comparison.csv")

def get_base_concern(most_recent_layoff_date):
    if pd.isnull(most_recent_layoff_date):
        return "Unknown"
    days_ago = (pd.Timestamp.now() - pd.to_datetime(most_recent_layoff_date)).days
    if days_ago <= 90:
        return "High"
    elif days_ago <= 365:
        return "Moderate"
    else:
        return "Lower"

def apply_hiring_modifier(base_concern, open_jobs):
    if open_jobs >= 100:
        if base_concern == "High":
            return "Moderate"
        elif base_concern == "Moderate":
            return "Lower"
    return base_concern

comparison_df['base_concern'] = comparison_df['most_recent_layoff'].apply(get_base_concern)
comparison_df['final_concern'] = comparison_df.apply(
    lambda row: apply_hiring_modifier(row['base_concern'], row['current_open_jobs']),
    axis=1
)

def highlight_concern(val):
    if val == "High":
        return "background-color: #d9534f; color: white;"
    elif val == "Moderate":
        return "background-color: #f0ad4e; color: white;"
    elif val == "Lower":
        return "background-color: #5cb85c; color: white;"
    return ""

styled_comparison = comparison_df.style.map(highlight_concern, subset=['base_concern', 'final_concern'])
st.dataframe(styled_comparison)


# Highlight the most "current" cases - layoffs in the last 6 months
comparison_df['most_recent_layoff'] = pd.to_datetime(comparison_df['most_recent_layoff'])
recent_cutoff = pd.Timestamp.now() - pd.Timedelta(days=180)
recent_layoffs = comparison_df[comparison_df['most_recent_layoff'] > recent_cutoff]

if len(recent_layoffs) > 0:
    st.subheader("⚠️ Companies with layoffs in the last 6 months, still actively hiring:")
    styled_recent = recent_layoffs.style.map(highlight_concern, subset=['base_concern', 'final_concern'])
    st.dataframe(styled_recent)
else:
    st.write("No companies in this list had layoffs in the last 6 months.")


st.caption(
    "Note: This comparison is limited to companies with publicly accessible hiring data "
    "(via Greenhouse job boards). Many companies in the layoffs dataset are not included "
    "because they don't expose this data publicly."
)

st.divider()
st.markdown(
    """
    <div style="text-align: center; padding: 20px 0; color: #888;">
        Built by <strong style="color: #d8d8d8;">Bhumika Verma - IT Graduate</strong> · Data Analyst in training<br>
        <span style="font-size: 14px;">Data: layoffs.fyi tracker (2020–2026) · Live hiring data via public Greenhouse job board APIs</span><br>
        <span style="font-size: 13px;">Built with Python, pandas, and Streamlit</span>
    </div>
    """,
    unsafe_allow_html=True
)