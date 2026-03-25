import streamlit as st
import pandas as pd
import plotly.graph_objects as go

# page config
st.set_page_config(page_title="Latvia Growth Monitor", layout="wide")

# ESI color palette
COLORS = {
    "Scaler": "#1B4F72",
    "HighGrowthFirm": "#2E86C1",
    "ConsistentHighGrowthFirm": "#2ECC71",
    "VeryHighGrowthFirm": "#E67E22",
    "Gazelle": "#8E44AD",
    "Mature": "#C0392B",
    "Scaleup": "#F1C40F",
    "Superstar": "#E74C3C",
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
st.sidebar.image("https://upload.wikimedia.org/wikipedia/commons/thumb/8/84/Flag_of_Latvia.svg/320px-Flag_of_Latvia.svg.png", width=200)
st.sidebar.title("Filters")

# region filter
all_regions = sorted(data["Region in country clean"].dropna().unique().tolist())
selected_regions = st.sidebar.multiselect("Select Region(s)", all_regions, default=[])

# industry filter
all_industries = sorted(data["NACE Rev. 2 main section"].dropna().unique().tolist())
selected_industries = st.sidebar.multiselect("Select Industry(ies)", all_industries, default=[])

# year filter
selected_year = st.sidebar.selectbox("Select Year", YEARS, index=4)

# apply filters
filtered = data.copy()
if selected_regions:
    filtered = filtered[filtered["Region in country clean"].isin(selected_regions)]
if selected_industries:
    filtered = filtered[filtered["NACE Rev. 2 main section"].isin(selected_industries)]

# --- HEADER ---
st.markdown(
    """
    <div style='text-align: center; padding: 10px 0 0 0;'>
        <h1 style='color: #1B4F72; margin-bottom: 0;'>Latvia Growth Monitor</h1>
        <p style='color: #5D6D7E; font-size: 18px; margin-top: 5px;'>
            Inspired by the European Scaleup Monitor ( Data Driven Entrepreneurship)
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("---")

# --- KPI CARDS ---
st.subheader(f"Overview — {selected_year}")

cols = st.columns(4)
top_cats = ["Scaler", "HighGrowthFirm", "ConsistentHighGrowthFirm", "VeryHighGrowthFirm"]

for i, cat in enumerate(top_cats):
    obs, num, pct = compute_stats(filtered, cat, selected_year)
    with cols[i]:
        st.metric(label=LABELS[cat], value=f"{num:,}", delta=f"{pct:.2f}% of {obs:,} firms")

cols2 = st.columns(4)
bot_cats = ["Gazelle", "Mature", "Scaleup", "Superstar"]

for i, cat in enumerate(bot_cats):
    obs, num, pct = compute_stats(filtered, cat, selected_year)
    with cols2[i]:
        st.metric(label=LABELS[cat], value=f"{num:,}", delta=f"{pct:.2f}% of {obs:,} firms")

st.markdown("---")

# --- CHART 1: Percentage of firms over time (line chart) ---
st.subheader("Growth Trends Over Time (2020–2024)")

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
            marker=dict(size=8),
        )
    )

fig_line.update_layout(
    yaxis_title="% of firms",
    xaxis_title="Year",
    template="plotly_white",
    height=450,
    legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5),
    margin=dict(l=40, r=40, t=20, b=80),
)
st.plotly_chart(fig_line, use_container_width=True)

st.markdown("---")

# --- CHART 2: Bar chart by category for selected year ---
st.subheader(f"Percentage of Firms by Category — {selected_year}")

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
        text=[f"{p:.2f}%" for p in bar_pcts],
        textposition="outside",
    )
)
fig_bar.update_layout(
    yaxis_title="% of firms",
    template="plotly_white",
    height=450,
    margin=dict(l=40, r=40, t=20, b=80),
)
st.plotly_chart(fig_bar, use_container_width=True)

st.markdown("---")

# --- CHART 3: Industry breakdown ---
st.subheader(f"Industry Breakdown — {selected_year}")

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

ind_df_chart = pd.DataFrame(ind_data).sort_values("Pct", ascending=True)

fig_ind = go.Figure(
    go.Bar(
        y=ind_df_chart["Industry"],
        x=ind_df_chart["Pct"],
        orientation="h",
        marker_color=COLORS[industry_cat],
        text=[f"{p:.2f}%" for p in ind_df_chart["Pct"]],
        textposition="outside",
    )
)
fig_ind.update_layout(
    xaxis_title="% of firms",
    template="plotly_white",
    height=max(400, len(ind_df_chart) * 30),
    margin=dict(l=350, r=40, t=20, b=40),
)
st.plotly_chart(fig_ind, use_container_width=True)

st.markdown("---")

# --- CHART 4: Regional breakdown ---
st.subheader(f"Regional Breakdown — {selected_year}")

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

reg_df_chart = pd.DataFrame(reg_data).sort_values("Pct", ascending=True)

fig_reg = go.Figure(
    go.Bar(
        y=reg_df_chart["Region"],
        x=reg_df_chart["Pct"],
        orientation="h",
        marker_color=COLORS[region_cat],
        text=[f"{p:.2f}%" for p in reg_df_chart["Pct"]],
        textposition="outside",
    )
)
fig_reg.update_layout(
    xaxis_title="% of firms",
    template="plotly_white",
    height=max(400, len(reg_df_chart) * 28),
    margin=dict(l=200, r=40, t=20, b=40),
)
st.plotly_chart(fig_reg, use_container_width=True)

st.markdown("---")

# --- CHART 5: Heatmap industries x years ---
st.subheader("Heatmap: Industries Over Time")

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

fig_heat = go.Figure(
    go.Heatmap(
        z=heat_data,
        x=[str(y) for y in YEARS],
        y=heat_industries,
        colorscale="YlOrRd",
        text=[[f"{v:.1f}%" if v is not None else "" for v in row] for row in heat_data],
        texttemplate="%{text}",
        hovertemplate="Industry: %{y}<br>Year: %{x}<br>%% of firms: %{z:.2f}%<extra></extra>",
    )
)
fig_heat.update_layout(
    template="plotly_white",
    height=max(400, len(heat_industries) * 30),
    margin=dict(l=350, r=40, t=20, b=40),
)
st.plotly_chart(fig_heat, use_container_width=True)

st.markdown("---")

# --- FOOTER ---
st.markdown(
    """
    <div style='text-align: center; color: #95A5A6; padding: 20px 0;'>
        <p><b>Zubair Sheik Assignment Dashboard</b></p>
    </div>
    """,
    unsafe_allow_html=True,
)
