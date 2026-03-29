import streamlit as st
import pandas as pd
import plotly.graph_objects as go

# page config
st.set_page_config(page_title="Latvia Growth Monitor", layout="wide")

# WHU-inspired color palette — navy, burgundy, professional tones
WHU_NAVY = "#002855"
WHU_BURGUNDY = "#8B1A1A"
WHU_GOLD = "#C7A94F"
WHU_LIGHT = "#F5F5F0"
WHU_GRAY = "#4A4A4A"

COLORS = {
    "Scaler": "#002855",
    "HighGrowthFirm": "#1A5276",
    "ConsistentHighGrowthFirm": "#2E86C1",
    "VeryHighGrowthFirm": "#8B1A1A",
    "Gazelle": "#C7A94F",
    "Mature": "#5B2C6F",
    "Scaleup": "#117A65",
    "Superstar": "#B7410E",
}

LABELS = {
    "Scaler": "Scalers",
    "HighGrowthFirm": "High-Growth Firms",
    "ConsistentHighGrowthFirm": "Consistent HGFs",
    "VeryHighGrowthFirm": "Consistent Hypergrowers",
    "Gazelle": "Gazelles",
    "Mature": "Mature HGFs",
    "Scaleup": "Scaleups",
    "Superstar": "Superstars",
}

YEARS = [2020, 2021, 2022, 2023, 2024]
CATEGORIES = list(LABELS.keys())

# --- CUSTOM CSS ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

    .main .block-container {
        padding-top: 1rem;
        max-width: 1200px;
    }

    h1, h2, h3 {
        font-family: 'Inter', sans-serif !important;
        color: #002855 !important;
    }

    .stMetric {
        background: linear-gradient(135deg, #002855 0%, #1A5276 100%);
        padding: 18px 16px;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0, 40, 85, 0.15);
    }
    .stMetric label {
        color: rgba(255,255,255,0.85) !important;
        font-size: 13px !important;
        font-weight: 500 !important;
    }
    .stMetric [data-testid="stMetricValue"] {
        color: #FFFFFF !important;
        font-weight: 700 !important;
        font-size: 28px !important;
    }
    .stMetric [data-testid="stMetricDelta"] {
        color: #C7A94F !important;
        font-size: 12px !important;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #002855 0%, #001a3a 100%);
    }
    section[data-testid="stSidebar"] .stMarkdown,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] .stSelectbox label,
    section[data-testid="stSidebar"] .stMultiSelect label {
        color: #FFFFFF !important;
    }
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {
        color: #C7A94F !important;
    }

    .section-divider {
        border: none;
        height: 2px;
        background: linear-gradient(to right, transparent, #002855, transparent);
        margin: 30px 0;
    }

    .chart-container {
        background: #FFFFFF;
        border-radius: 12px;
        padding: 10px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.06);
        margin-bottom: 10px;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    df = pd.read_excel("LV_with_variables.xlsx")
    return df


def compute_stats(df, category, year):
    """Compute obs, num, and % for a given category and year."""
    col = f"{category} {year}"
    if col not in df.columns:
        return 0, 0, 0.0
    valid = df[df[col] != "n.a."][col]
    valid = pd.to_numeric(valid, errors="coerce").dropna()
    obs = len(valid)
    num = int(valid.sum())
    pct = (num / obs * 100) if obs > 0 else 0.0
    return obs, num, pct


# load data
data = load_data()

# --- SIDEBAR FILTERS ---
st.sidebar.markdown("""
<div style='text-align: center; padding: 15px 0 5px 0;'>
    <img src='https://upload.wikimedia.org/wikipedia/commons/thumb/8/84/Flag_of_Latvia.svg/320px-Flag_of_Latvia.svg.png' width='160' style='border-radius: 6px; box-shadow: 0 2px 8px rgba(0,0,0,0.3);'/>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("### Filters")

# region filter
all_regions = sorted(data["Region in country clean"].dropna().unique().tolist())
selected_regions = st.sidebar.multiselect("Select Region(s)", all_regions, default=[])

# industry filter
all_industries = sorted(data["NACE Rev. 2 main section"].dropna().unique().tolist())
selected_industries = st.sidebar.multiselect("Select Industry(ies)", all_industries, default=[])

# year filter
selected_year = st.sidebar.selectbox("Select Year", YEARS, index=4)

st.sidebar.markdown("---")
st.sidebar.markdown("""
<div style='text-align: center; padding: 10px 0; color: rgba(255,255,255,0.5); font-size: 11px;'>
    WHU — Otto Beisheim School of Management<br>
    Data Driven Entrepreneurship
</div>
""", unsafe_allow_html=True)

# apply filters
filtered = data.copy()
if selected_regions:
    filtered = filtered[filtered["Region in country clean"].isin(selected_regions)]
if selected_industries:
    filtered = filtered[filtered["NACE Rev. 2 main section"].isin(selected_industries)]

# --- HEADER ---
st.markdown("""
<div style='text-align: center; padding: 30px 20px; background: linear-gradient(135deg, #002855 0%, #1A5276 60%, #8B1A1A 100%); border-radius: 14px; margin-bottom: 20px; box-shadow: 0 6px 20px rgba(0,40,85,0.25);'>
    <h1 style='color: #FFFFFF; margin-bottom: 4px; font-size: 2.4rem; font-weight: 700; letter-spacing: -0.5px;'>
        Latvia Growth Monitor
    </h1>
    <p style='color: #C7A94F; font-size: 16px; margin-top: 0; font-weight: 400; letter-spacing: 1px;'>
        Inspired by the European Scaleup Monitor &nbsp;|&nbsp; Data Driven Entrepreneurship
    </p>
</div>
""", unsafe_allow_html=True)

# --- KPI CARDS ---
st.markdown(f"### Overview — {selected_year}")

cols = st.columns(4)
top_cats = ["Scaler", "HighGrowthFirm", "ConsistentHighGrowthFirm", "VeryHighGrowthFirm"]

for i, cat in enumerate(top_cats):
    obs, num, pct = compute_stats(filtered, cat, selected_year)
    with cols[i]:
        st.metric(label=LABELS[cat], value=f"{num:,}", delta=f"{pct:.1f}% of {obs:,} firms")

cols2 = st.columns(4)
bot_cats = ["Gazelle", "Mature", "Scaleup", "Superstar"]

for i, cat in enumerate(bot_cats):
    obs, num, pct = compute_stats(filtered, cat, selected_year)
    with cols2[i]:
        st.metric(label=LABELS[cat], value=f"{num:,}", delta=f"{pct:.1f}% of {obs:,} firms")

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

# --- CHART 1: Percentage of firms over time (line chart) ---
st.markdown("### Growth Trends Over Time (2020–2024)")

selected_cats = st.multiselect(
    "Select categories to display",
    CATEGORIES,
    default=["Scaler", "HighGrowthFirm", "ConsistentHighGrowthFirm", "VeryHighGrowthFirm"],
    format_func=lambda x: LABELS[x],
)

fig_line = go.Figure()
for cat in selected_cats:
    pcts = []
    for y in YEARS:
        _, _, pct = compute_stats(filtered, cat, y)
        pcts.append(pct)
    fig_line.add_trace(
        go.Scatter(
            x=YEARS,
            y=pcts,
            mode="lines+markers",
            name=LABELS[cat],
            line=dict(color=COLORS[cat], width=3),
            marker=dict(size=9),
        )
    )

fig_line.update_layout(
    yaxis_title="% of firms",
    xaxis_title="Year",
    template="plotly_white",
    height=460,
    legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5),
    margin=dict(l=40, r=40, t=20, b=80),
    font=dict(family="Inter, sans-serif"),
    plot_bgcolor="rgba(0,0,0,0)",
)
st.plotly_chart(fig_line, use_container_width=True)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

# --- CHART 2: Bar chart by category for selected year ---
st.markdown(f"### Percentage of Firms by Category — {selected_year}")

bar_pcts = []
bar_labels = []
bar_colors = []

for cat in CATEGORIES:
    _, _, pct = compute_stats(filtered, cat, selected_year)
    bar_pcts.append(pct)
    bar_labels.append(LABELS[cat])
    bar_colors.append(COLORS[cat])

fig_bar = go.Figure(
    go.Bar(
        x=bar_labels,
        y=bar_pcts,
        marker_color=bar_colors,
        text=[f"{p:.1f}%" for p in bar_pcts],
        textposition="outside",
        textfont=dict(size=13, color=WHU_GRAY),
    )
)
fig_bar.update_layout(
    yaxis_title="% of firms",
    template="plotly_white",
    height=460,
    margin=dict(l=40, r=40, t=20, b=80),
    font=dict(family="Inter, sans-serif"),
    plot_bgcolor="rgba(0,0,0,0)",
)
st.plotly_chart(fig_bar, use_container_width=True)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

# --- CHART 3: Industry breakdown ---
st.markdown(f"### Industry Breakdown — {selected_year}")

industry_cat = st.selectbox(
    "Select category for industry breakdown",
    CATEGORIES,
    index=0,
    format_func=lambda x: LABELS[x],
    key="industry_cat",
)

industries = filtered["NACE Rev. 2 main section"].dropna().unique().tolist()
ind_data = []

for ind in industries:
    ind_df = filtered[filtered["NACE Rev. 2 main section"] == ind]
    obs, num, pct = compute_stats(ind_df, industry_cat, selected_year)
    if obs >= 30:
        short_name = ind.split(" - ")[0] if " - " in ind else ind
        ind_data.append({"Industry": ind, "Short": short_name, "Pct": pct, "Num": num, "Obs": obs})

ind_df_chart = pd.DataFrame(ind_data)
if ind_df_chart.empty:
    st.info("No industries with enough observations (≥30 firms) for the current filters.")
    st.stop()
ind_df_chart = ind_df_chart.sort_values("Pct", ascending=True)

fig_ind = go.Figure(
    go.Bar(
        y=ind_df_chart["Industry"],
        x=ind_df_chart["Pct"],
        orientation="h",
        marker_color=COLORS[industry_cat],
        text=[f"{p:.1f}%" for p in ind_df_chart["Pct"]],
        textposition="outside",
        textfont=dict(size=12, color=WHU_GRAY),
    )
)
fig_ind.update_layout(
    xaxis_title="% of firms",
    template="plotly_white",
    height=max(400, len(ind_df_chart) * 32),
    margin=dict(l=350, r=60, t=20, b=40),
    font=dict(family="Inter, sans-serif"),
    plot_bgcolor="rgba(0,0,0,0)",
)
st.plotly_chart(fig_ind, use_container_width=True)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

# --- CHART 4: Regional breakdown ---
st.markdown(f"### Regional Breakdown — {selected_year}")

region_cat = st.selectbox(
    "Select category for regional breakdown",
    CATEGORIES,
    index=0,
    format_func=lambda x: LABELS[x],
    key="region_cat",
)

regions = filtered["Region in country clean"].dropna().unique().tolist()
reg_data = []

for reg in regions:
    reg_df = filtered[filtered["Region in country clean"] == reg]
    obs, num, pct = compute_stats(reg_df, region_cat, selected_year)
    if obs >= 20:
        reg_data.append({"Region": reg, "Pct": pct, "Num": num, "Obs": obs})

reg_df_chart = pd.DataFrame(reg_data)
if reg_df_chart.empty:
    st.info("No regions with enough observations (≥20 firms) for the current filters.")
    st.stop()
reg_df_chart = reg_df_chart.sort_values("Pct", ascending=True)

fig_reg = go.Figure(
    go.Bar(
        y=reg_df_chart["Region"],
        x=reg_df_chart["Pct"],
        orientation="h",
        marker_color=COLORS[region_cat],
        text=[f"{p:.1f}%" for p in reg_df_chart["Pct"]],
        textposition="outside",
        textfont=dict(size=12, color=WHU_GRAY),
    )
)
fig_reg.update_layout(
    xaxis_title="% of firms",
    template="plotly_white",
    height=max(400, len(reg_df_chart) * 30),
    margin=dict(l=200, r=60, t=20, b=40),
    font=dict(family="Inter, sans-serif"),
    plot_bgcolor="rgba(0,0,0,0)",
)
st.plotly_chart(fig_reg, use_container_width=True)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

# --- CHART 5: Heatmap industries x years ---
st.markdown("### Heatmap: Industries Over Time")

heatmap_cat = st.selectbox(
    "Select category for heatmap",
    CATEGORIES,
    index=0,
    format_func=lambda x: LABELS[x],
    key="heatmap_cat",
)

heat_industries = []
heat_data = []

for ind in sorted(filtered["NACE Rev. 2 main section"].dropna().unique().tolist()):
    ind_df = filtered[filtered["NACE Rev. 2 main section"] == ind]
    row = []
    has_data = False
    for y in YEARS:
        obs, num, pct = compute_stats(ind_df, heatmap_cat, y)
        if obs >= 30:
            row.append(round(pct, 2))
            has_data = True
        else:
            row.append(None)
    if has_data:
        heat_industries.append(ind)
        heat_data.append(row)

if not heat_data:
    st.info("No industries with enough observations (≥30 firms) for the heatmap.")
    st.stop()

fig_heat = go.Figure(
    go.Heatmap(
        z=heat_data,
        x=[str(y) for y in YEARS],
        y=heat_industries,
        colorscale=[
            [0, "#F5F5F0"],
            [0.25, "#C7A94F"],
            [0.5, "#1A5276"],
            [0.75, "#002855"],
            [1, "#8B1A1A"],
        ],
        text=[[f"{v:.1f}%" if v is not None else "" for v in row] for row in heat_data],
        texttemplate="%{text}",
        textfont=dict(color="#FFFFFF", size=12),
        hovertemplate="Industry: %{y}<br>Year: %{x}<br>%% of firms: %{z:.2f}%<extra></extra>",
    )
)
fig_heat.update_layout(
    template="plotly_white",
    height=max(400, len(heat_industries) * 32),
    margin=dict(l=350, r=40, t=20, b=40),
    font=dict(family="Inter, sans-serif"),
    plot_bgcolor="rgba(0,0,0,0)",
)
st.plotly_chart(fig_heat, use_container_width=True)

st.markdown('<div class="section-divider"></div>', unsafe_allow_html=True)

# --- FOOTER ---
st.markdown("""
<div style='text-align: center; padding: 25px 0;'>
    <p style='color: #002855; font-size: 14px; font-weight: 600; letter-spacing: 0.5px; margin-bottom: 4px;'>
        Zubair Sheik Assignment Dashboard
    </p>
    <p style='color: #999; font-size: 11px; margin-top: 0;'>
        WHU — Otto Beisheim School of Management &nbsp;|&nbsp; Data Driven Entrepreneurship
    </p>
</div>
""", unsafe_allow_html=True)
