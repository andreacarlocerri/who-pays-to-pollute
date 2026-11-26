"""Who Pays to Pollute? The EU Emissions Trading System, 2013-2024.

Run:   streamlit run app.py
Data:  data/clean/ets_clean.csv  (made by notebooks/02_cleaning.ipynb)
"""
import pandas as pd
import plotly.express as px
import streamlit as st

FIRST, LAST = 2013, 2024
POWER = "Combustion (mainly power)"

# One fixed colour per sector group, so colours match across all charts
COLORS = {
    POWER: "#4C78A8",
    "Metals (iron, steel, aluminium)": "#E45756",
    "Cement, lime & minerals": "#F58518",
    "Chemicals & refining": "#72B7B2",
    "Paper & other": "#B279A2",
}

# The map needs 3-letter country codes
ISO3 = {
    "AT": "AUT", "BE": "BEL", "BG": "BGR", "CY": "CYP", "CZ": "CZE", "DE": "DEU", "DK": "DNK",
    "EE": "EST", "ES": "ESP", "FI": "FIN", "FR": "FRA", "GR": "GRC", "HR": "HRV", "HU": "HUN",
    "IE": "IRL", "IT": "ITA", "LT": "LTU", "LU": "LUX", "LV": "LVA", "MT": "MLT", "NL": "NLD",
    "PL": "POL", "PT": "PRT", "RO": "ROU", "SE": "SWE", "SI": "SVN", "SK": "SVK",
}

st.set_page_config(page_title="Who Pays to Pollute?", page_icon="🏭", layout="wide")


# ======================= 1. Load the data =======================
@st.cache_data  # read the CSV only once, not on every click
def load_data():
    df = pd.read_csv("data/clean/ets_clean.csv")
    df["emissions_mt"] = df["verified_emissions"] / 1_000_000  # tonnes -> million tonnes (Mt)
    df["free_mt"] = df["free_allocation"] / 1_000_000
    df["group"] = "Industry"
    df.loc[df["sector_group"] == POWER, "group"] = "Power"
    return df


df = load_data()
countries_only = df[df["country"] != "EU-27"]

# ======================= 2. Sidebar =======================
st.sidebar.header("Explore")
country_list = ["EU-27"] + sorted(countries_only["country"].unique())
focus = st.sidebar.selectbox("Country", country_list, index=country_list.index("Germany"))
if focus == "EU-27":
    default_compare = ["Germany"]
else:
    default_compare = ["EU-27"]
compare = st.sidebar.multiselect("Compare with", [c for c in country_list if c != focus], default=default_compare)
sectors = st.sidebar.multiselect("Sector groups", list(COLORS), default=list(COLORS))
st.sidebar.caption("Data: European Environment Agency, EU ETS data from the Union Registry. "
                   "Power plants and factories only (no aviation or shipping).")

if len(sectors) == 0:
    st.warning("Pick at least one sector group in the sidebar.")
    st.stop()

# Data for the chosen country
focus_df = df[df["country"] == focus]

# ======================= 3. Title =======================
st.title("🏭 Who Pays to Pollute?")
st.markdown(
    "In the **EU Emissions Trading System (ETS)**, power plants and factories must hand in one allowance "
    "for every tonne of CO₂ they emit. Power plants mostly **buy** their allowances. Heavy industry mostly gets "
    "them **for free**, to protect it from competition outside the EU. *So who actually pays, and who actually cuts?*"
)

# ======================= 4. KPI cards =======================
# Total emissions per year
total = focus_df.groupby("year")["emissions_mt"].sum()
change_pct = (total[LAST] / total[FIRST] - 1) * 100

# How much of the total cut came from power?
power = focus_df[focus_df["group"] == "Power"].groupby("year")["emissions_mt"].sum()
total_cut = total[FIRST] - total[LAST]
power_cut = power[FIRST] - power[LAST]

# Industry: free allowances vs emissions
industry = focus_df[focus_df["group"] == "Industry"]
industry_last = industry[industry["year"] == LAST]
industry_balance = industry["free_mt"].sum() - industry["emissions_mt"].sum()

st.subheader(f"{focus}, {FIRST}–{LAST}")
col1, col2, col3, col4 = st.columns(4)
col1.metric(f"Emissions {LAST}", f"{total[LAST]:,.0f} Mt", f"{change_pct:+.0f}% vs {FIRST}", delta_color="inverse",
            help="Verified CO₂-equivalent emissions of power plants and factories. Mt = million tonnes.")
if total_cut > 0:
    col2.metric("Share of the cut made by power", f"{power_cut / total_cut * 100:.0f}%",
                help="Part of the total emissions cut that came from combustion (mainly power plants).")
else:
    col2.metric("Share of the cut made by power", "n/a", help="Emissions did not go down.")
if industry_last["emissions_mt"].sum() > 0:
    free_share = industry_last["free_mt"].sum() / industry_last["emissions_mt"].sum() * 100
    col3.metric(f"Industry emissions covered for free ({LAST})", f"{free_share:.0f}%",
                help="Free allowances ÷ emissions, all sectors except power. Above 100% = more free allowances than emissions.")
else:
    col3.metric(f"Industry emissions covered for free ({LAST})", "n/a", help="No industry in the ETS.")
col4.metric(f"Industry: free allowances minus emissions", f"{industry_balance:+,.1f} Mt",
            help=f"Added up over {FIRST}–{LAST}. Positive = industry received more free allowances than it emitted.")

tab1, tab2, tab3, tab4, tab5 = st.tabs(["📉 Trend", "🏭 Sectors", "🎁 Free allowances", "🗺️ EU comparison", "📄 Data"])

# ======================= 5. Tab: trend =======================
with tab1:
    trend = df[df["country"].isin([focus] + compare) & df["sector_group"].isin(sectors)]
    trend = trend.groupby(["year", "country"], as_index=False)["emissions_mt"].sum()

    view = st.radio("Show", ["Change (2013 = 100)", "Absolute (Mt)"], horizontal=True)
    if view == "Change (2013 = 100)":
        # Index: divide every year by the country's 2013 value, so all lines start at 100
        start = trend[trend["year"] == FIRST].set_index("country")["emissions_mt"]
        trend["value"] = trend["emissions_mt"] / trend["country"].map(start) * 100
        y_label = "Emissions index (2013 = 100)"
    else:
        trend["value"] = trend["emissions_mt"]
        y_label = "Emissions (Mt CO₂e)"

    fig = px.line(trend, x="year", y="value", color="country", markers=True,
                  labels={"value": y_label, "year": "", "country": ""})
    st.plotly_chart(fig)
    st.caption("The index compares *percentage* change, so small and large countries fit on one chart.")

# ======================= 6. Tab: sectors =======================
with tab2:
    sector_df = focus_df[focus_df["sector_group"].isin(sectors)]
    left, right = st.columns(2)

    with left:
        st.markdown(f"**Emissions by sector – {focus}**")
        fig = px.area(sector_df, x="year", y="emissions_mt", color="sector_group", color_discrete_map=COLORS,
                      labels={"emissions_mt": "Mt CO₂e", "year": "", "sector_group": ""})
        fig.update_layout(legend=dict(orientation="h", y=-0.2))
        st.plotly_chart(fig)

    with right:
        st.markdown(f"**Change {FIRST} → {LAST} (%)**")
        by_year = sector_df.pivot_table(index="sector_group", columns="year", values="emissions_mt", aggfunc="sum")
        change = ((by_year[LAST] / by_year[FIRST] - 1) * 100).reset_index(name="change_pct")
        change = change.sort_values("change_pct")
        fig = px.bar(change, x="change_pct", y="sector_group", orientation="h", color="sector_group",
                     color_discrete_map=COLORS, text_auto=".0f", labels={"change_pct": "Change (%)", "sector_group": ""})
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig)

    st.markdown("**Power vs industry (2013 = 100)**")
    groups = focus_df.groupby(["year", "group"], as_index=False)["emissions_mt"].sum()
    start = groups[groups["year"] == FIRST].set_index("group")["emissions_mt"]
    groups["index"] = groups["emissions_mt"] / groups["group"].map(start) * 100
    fig = px.line(groups, x="year", y="index", color="group", markers=True,
                  color_discrete_map={"Power": COLORS[POWER], "Industry": "#E45756"},
                  labels={"index": "Index (2013 = 100)", "year": "", "group": ""})
    st.plotly_chart(fig)

# ======================= 7. Tab: free allowances =======================
with tab3:
    st.markdown("**Share of emissions covered by free allowances** (100% = every tonne free)")
    free = focus_df.groupby(["year", "sector_group"], as_index=False)[["free_mt", "emissions_mt"]].sum()
    free["free_share"] = free["free_mt"] / free["emissions_mt"] * 100
    fig = px.line(free, x="year", y="free_share", color="sector_group", color_discrete_map=COLORS, markers=True,
                  labels={"free_share": "Covered for free (%)", "year": "", "sector_group": ""})
    fig.add_hline(y=100, line_dash="dash", line_color="grey")
    st.plotly_chart(fig)

    left, right = st.columns(2)

    with left:
        st.markdown(f"**Free allowances minus emissions, {FIRST}–{LAST} (Mt)**")
        balance = focus_df.groupby("sector_group", as_index=False)[["free_mt", "emissions_mt"]].sum()
        balance["balance"] = balance["free_mt"] - balance["emissions_mt"]
        balance["result"] = "Had to buy the rest"
        balance.loc[balance["balance"] > 0, "result"] = "Got more free than emitted"
        fig = px.bar(balance.sort_values("balance"), x="balance", y="sector_group", orientation="h", color="result",
                     color_discrete_map={"Got more free than emitted": "#E45756", "Had to buy the rest": "#4C78A8"},
                     text_auto=",.0f", labels={"balance": "Mt CO₂e", "sector_group": "", "result": ""})
        fig.update_layout(legend=dict(orientation="h", y=-0.2))
        st.plotly_chart(fig)

    with right:
        st.markdown("**Who pays vs who cuts – every country and sector**")
        keys = ["country", "sector_group"]
        bubbles = countries_only.groupby(keys)[["free_mt", "emissions_mt"]].sum()
        bubbles["mt_first"] = countries_only[countries_only["year"] == FIRST].groupby(keys)["emissions_mt"].sum()
        bubbles["mt_last"] = countries_only[countries_only["year"] == LAST].groupby(keys)["emissions_mt"].sum()
        bubbles = bubbles[bubbles["mt_first"] >= 1].reset_index()  # skip tiny sectors (< 1 Mt)
        bubbles["free_share"] = bubbles["free_mt"] / bubbles["emissions_mt"] * 100
        bubbles["change"] = (bubbles["mt_last"] / bubbles["mt_first"] - 1) * 100

        fig = px.scatter(bubbles, x="free_share", y="change", size="mt_first", color="sector_group",
                         color_discrete_map=COLORS, hover_name="country", size_max=40,
                         labels={"free_share": "Covered for free, 2013–2024 (%)", "change": "Emissions change 2013→2024 (%)",
                                 "mt_first": "Mt in 2013", "sector_group": ""})
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig)
        r = bubbles["free_share"].corr(bubbles["change"])
        st.caption(f"Each bubble = one sector in one country (≥ 1 Mt in 2013). Correlation r = **{r:.2f}** (moderate): "
                   "sectors that got more for free tended to cut *less*. A correlation, not proof of cause.")

# ======================= 8. Tab: EU comparison =======================
with tab4:
    # One row per country with all the numbers we want to compare
    by_year = countries_only.pivot_table(index="country", columns="year", values="emissions_mt", aggfunc="sum")
    ind_all = countries_only[countries_only["group"] == "Industry"]
    ind_last = ind_all[ind_all["year"] == LAST]

    league = pd.DataFrame({
        "Emissions change (%)": (by_year[LAST] / by_year[FIRST] - 1) * 100,
        f"Emissions {LAST} (Mt)": by_year[LAST],
        f"Industry covered for free {LAST} (%)": ind_last.groupby("country")["free_mt"].sum()
                                                 / ind_last.groupby("country")["emissions_mt"].sum() * 100,
        "Industry: free minus emissions (Mt)": ind_all.groupby("country")["free_mt"].sum()
                                               - ind_all.groupby("country")["emissions_mt"].sum(),
    })
    codes = countries_only.drop_duplicates("country").set_index("country")["country_code"]
    league["iso3"] = codes.map(ISO3)
    league = league.reset_index()

    metric = st.selectbox("Metric", [c for c in league.columns if c not in ("country", "iso3")])
    fig = px.choropleth(league, locations="iso3", color=metric, hover_name="country", scope="europe",
                        color_continuous_scale="Reds")
    fig.update_geos(fitbounds="locations", visible=False)
    fig.update_layout(height=520, margin=dict(l=0, r=0, t=0, b=0))
    st.plotly_chart(fig)
    st.caption("Darker red = higher value.")

    # Ranking: biggest cut first for "change", otherwise biggest value first
    ascending = metric == "Emissions change (%)"
    ranking = league.sort_values(metric, ascending=ascending).reset_index(drop=True)
    ranking.index = ranking.index + 1  # rank 1, 2, 3 ...
    if focus in ranking["country"].values:
        rank = ranking.index[ranking["country"] == focus][0]
        st.markdown(f"**{focus}** ranks **#{rank} of 27** on *{metric}*.")
    st.dataframe(ranking.drop(columns="iso3").round(1))

# ======================= 9. Tab: data =======================
with tab5:
    table = df[df["country"].isin([focus] + compare)][["year", "country", "sector_group", "verified_emissions", "free_allocation"]]
    st.dataframe(table, hide_index=True)
    st.download_button("Download as CSV", table.to_csv(index=False), "ets_selection.csv", "text/csv")

# ======================= 10. Method =======================
with st.expander("Method and caveats"):
    st.markdown("""
- **2013–2024:** the ETS started covering more activities in 2013 (Phase 3), so earlier years are not comparable. 2025 is left out because several countries had not finished reporting when the data was published.
- **Power plants and factories only:** aviation and shipping are left out.
- **"Power"** = the activity *combustion of fuels*. It also includes boilers at factories. **"Industry"** = all other activities.
- **Above 100% covered for free** means a sector got more free allowances than it emitted.
- **EU-27** = the 27 current member states added up (UK left out in all years).
- **Correlation ≠ causation:** industry also has fewer low-carbon options than power.
""")
st.caption("Andrea Carlo Cerri · Data: European Environment Agency · Python, pandas, Plotly, Streamlit")
