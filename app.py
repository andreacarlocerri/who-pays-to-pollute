# Who Pays to Pollute? - EU Emissions Trading System, 2013-2024
# run with: streamlit run app.py

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

FIRST = 2013
LAST = 2024
POWER = "Combustion (mainly power)"

# same colour for each sector in every chart
COLORS = {
    POWER: "#4C78A8",
    "Metals (iron, steel, aluminium)": "#E45756",
    "Cement, lime & minerals": "#F58518",
    "Chemicals & refining": "#72B7B2",
    "Paper & other": "#B279A2",
}

st.set_page_config(page_title="Who Pays to Pollute?", layout="wide")


@st.cache_data  # read the csv only once
def load_data():
    df = pd.read_csv("data/clean/ets_clean.csv")
    df["emissions_mt"] = df["verified_emissions"] / 1_000_000  # million tonnes
    df["free_mt"] = df["free_allocation"] / 1_000_000
    df["group"] = "Industry"
    df.loc[df["sector_group"] == POWER, "group"] = "Power"
    return df


df = load_data()
countries_only = df[df["country"] != "EU-27"]

# --- sidebar ---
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
                   "Power plants and factories only, no aviation or shipping.")

if len(sectors) == 0:
    st.warning("Pick at least one sector group.")
    st.stop()

focus_df = df[df["country"] == focus]

# --- title ---
st.title("Who Pays to Pollute?")
st.write(
    "In the EU Emissions Trading System (ETS), power plants and factories need one allowance for every tonne "
    "of CO2 they emit. Power plants mostly **buy** them, heavy industry mostly gets them **for free**. "
    "So who actually pays, and who actually cuts?"
)

# --- KPI cards ---
total = focus_df.groupby("year")["emissions_mt"].sum()
change_pct = (total[LAST] / total[FIRST] - 1) * 100

power = focus_df[focus_df["group"] == "Power"].groupby("year")["emissions_mt"].sum()
total_cut = total[FIRST] - total[LAST]
power_cut = power[FIRST] - power[LAST]

industry = focus_df[focus_df["group"] == "Industry"]
industry_last = industry[industry["year"] == LAST]
industry_balance = industry["free_mt"].sum() - industry["emissions_mt"].sum()

st.subheader(f"{focus}, {FIRST}-{LAST}")
col1, col2, col3, col4 = st.columns(4)

col1.metric(f"Emissions {LAST}", f"{total[LAST]:,.0f} Mt", f"{change_pct:+.0f}% vs {FIRST}", delta_color="inverse")

if total_cut > 0:
    col2.metric("Share of the cut made by power", f"{power_cut / total_cut * 100:.0f}%")
else:
    col2.metric("Share of the cut made by power", "n/a")

if industry_last["emissions_mt"].sum() > 0:
    free_share = industry_last["free_mt"].sum() / industry_last["emissions_mt"].sum() * 100
    col3.metric(f"Industry covered for free ({LAST})", f"{free_share:.0f}%")
else:
    col3.metric(f"Industry covered for free ({LAST})", "n/a")

col4.metric("Industry: free allowances minus emissions", f"{industry_balance:+,.1f} Mt")

tab1, tab2, tab3, tab4, tab5 = st.tabs(["Trend", "Sectors", "Free allowances", "EU comparison", "Data"])

# --- tab 1: trend ---
with tab1:
    trend = df[df["country"].isin([focus] + compare) & df["sector_group"].isin(sectors)]
    trend = trend.pivot_table(index="year", columns="country", values="emissions_mt", aggfunc="sum")

    view = st.radio("Show", ["Change (2013 = 100)", "Absolute (Mt)"], horizontal=True)
    if view == "Change (2013 = 100)":
        # divide each year by the 2013 value, so every line starts at 100
        trend = trend / trend.loc[FIRST] * 100
        st.line_chart(trend, x_label="Year", y_label="Emissions (2013 = 100)")
    else:
        st.line_chart(trend, x_label="Year", y_label="Emissions (Mt CO2e)")

# --- tab 2: sectors ---
with tab2:
    sector_df = focus_df[focus_df["sector_group"].isin(sectors)]
    if sector_df.empty:
        st.info(f"{focus} has no installations in the chosen sector groups.")
    else:
        by_year = sector_df.pivot_table(index="year", columns="sector_group", values="emissions_mt", aggfunc="sum")
        by_year = by_year.reindex(range(FIRST, LAST + 1))  # some sectors are missing in some years

        left, right = st.columns(2)
        with left:
            st.markdown(f"**Emissions by sector, {focus} (Mt)**")
            st.area_chart(by_year, color=[COLORS[s] for s in by_year.columns], x_label="Year")

        with right:
            st.markdown(f"**Change {FIRST} to {LAST} (%)**")
            change = ((by_year.loc[LAST] / by_year.loc[FIRST] - 1) * 100).sort_values()
            fig, ax = plt.subplots(figsize=(6, 3.5))
            ax.barh(change.index, change.values, color=[COLORS[s] for s in change.index])
            ax.axvline(0, color="grey", linewidth=0.8)
            ax.set_xlabel("Change (%)")
            ax.spines[["top", "right"]].set_visible(False)
            st.pyplot(fig)

    st.markdown("**Power vs industry (2013 = 100)**")
    groups = focus_df.pivot_table(index="year", columns="group", values="emissions_mt", aggfunc="sum")
    groups = groups / groups.loc[FIRST] * 100
    group_colors = {"Industry": "#E45756", "Power": "#4C78A8"}
    st.line_chart(groups, color=[group_colors[g] for g in groups.columns], x_label="Year", y_label="2013 = 100")

# --- tab 3: free allowances ---
with tab3:
    st.markdown("**Share of emissions covered by free allowances (%)** (100% = every tonne for free)")
    free = focus_df.pivot_table(index="year", columns="sector_group", values="free_mt", aggfunc="sum")
    emitted = focus_df.pivot_table(index="year", columns="sector_group", values="emissions_mt", aggfunc="sum")
    free_share = free / emitted * 100
    st.line_chart(free_share, color=[COLORS[s] for s in free_share.columns], x_label="Year", y_label="Covered for free (%)")

    left, right = st.columns(2)

    with left:
        st.markdown(f"**Free allowances minus emissions, {FIRST}-{LAST} (Mt)**")
        balance = focus_df.groupby("sector_group")[["free_mt", "emissions_mt"]].sum()
        balance["balance"] = balance["free_mt"] - balance["emissions_mt"]
        balance = balance.sort_values("balance")
        bar_colors = ["#E45756" if b > 0 else "#4C78A8" for b in balance["balance"]]
        fig, ax = plt.subplots(figsize=(6, 3.5))
        ax.barh(balance.index, balance["balance"], color=bar_colors)
        ax.axvline(0, color="grey", linewidth=0.8)
        ax.set_xlabel("Mt CO2e (red = got more free than emitted)")
        ax.spines[["top", "right"]].set_visible(False)
        st.pyplot(fig)

    with right:
        st.markdown("**Who pays vs who cuts (every country and sector)**")
        keys = ["country", "sector_group"]
        totals = countries_only.groupby(keys, as_index=False)[["free_mt", "emissions_mt"]].sum()
        start = countries_only[countries_only["year"] == FIRST][keys + ["emissions_mt"]].rename(columns={"emissions_mt": "mt_first"})
        end = countries_only[countries_only["year"] == LAST][keys + ["emissions_mt"]].rename(columns={"emissions_mt": "mt_last"})
        bubbles = totals.merge(start, on=keys).merge(end, on=keys)
        bubbles = bubbles[bubbles["mt_first"] >= 1]  # skip very small sectors
        bubbles["free_share"] = bubbles["free_mt"] / bubbles["emissions_mt"] * 100
        bubbles["change"] = (bubbles["mt_last"] / bubbles["mt_first"] - 1) * 100

        fig, ax = plt.subplots(figsize=(6, 4))
        for sector, color in COLORS.items():
            points = bubbles[bubbles["sector_group"] == sector]
            ax.scatter(points["free_share"], points["change"], s=points["mt_first"] * 1.5 + 10,
                       alpha=0.6, color=color, label=sector)
        ax.axhline(0, color="grey", linewidth=0.8)
        ax.set_xlabel("Covered for free, 2013-2024 (%)")
        ax.set_ylabel("Emissions change 2013-2024 (%)")
        ax.spines[["top", "right"]].set_visible(False)
        ax.legend(fontsize=7)
        st.pyplot(fig)

        r = bubbles["free_share"].corr(bubbles["change"])
        st.caption(f"One bubble = one sector in one country (at least 1 Mt in 2013), size = emissions in 2013. "
                   f"Correlation: {r:.2f} (moderate). Sectors that got more for free tended to cut less, "
                   "but this doesn't prove cause.")

# --- tab 4: EU comparison ---
with tab4:
    by_country = countries_only.pivot_table(index="country", columns="year", values="emissions_mt", aggfunc="sum")
    ind_all = countries_only[countries_only["group"] == "Industry"]
    ind_last = ind_all[ind_all["year"] == LAST]

    league = pd.DataFrame({
        "Emissions change (%)": (by_country[LAST] / by_country[FIRST] - 1) * 100,
        f"Emissions {LAST} (Mt)": by_country[LAST],
        f"Industry covered for free {LAST} (%)": ind_last.groupby("country")["free_mt"].sum()
                                                 / ind_last.groupby("country")["emissions_mt"].sum() * 100,
        "Industry: free minus emissions (Mt)": ind_all.groupby("country")["free_mt"].sum()
                                               - ind_all.groupby("country")["emissions_mt"].sum(),
    })

    metric = st.selectbox("Metric", list(league.columns))

    # ranking: for emissions change the biggest cut comes first
    ascending = metric == "Emissions change (%)"
    ranking = league.sort_values(metric, ascending=ascending)

    if focus in ranking.index:
        rank = list(ranking.index).index(focus) + 1
        st.markdown(f"**{focus}** is **#{rank} of 27** on {metric}.")

    # bar chart of all 27 countries, the chosen country in red
    chart = ranking[metric].dropna().iloc[::-1]  # reverse so number 1 is at the top
    bar_colors = ["#E45756" if c == focus else "#B0B0B0" for c in chart.index]
    fig, ax = plt.subplots(figsize=(8, 7))
    ax.barh(chart.index, chart.values, color=bar_colors)
    ax.axvline(0, color="grey", linewidth=0.8)
    ax.set_xlabel(metric)
    ax.spines[["top", "right"]].set_visible(False)
    st.pyplot(fig)

    st.dataframe(ranking.round(1))

# --- tab 5: data ---
with tab5:
    table = df[df["country"].isin([focus] + compare)][["year", "country", "sector_group", "verified_emissions", "free_allocation"]]
    st.dataframe(table, hide_index=True)
    st.download_button("Download as CSV", table.to_csv(index=False), "ets_selection.csv", "text/csv")

# --- notes ---
with st.expander("Method and limits"):
    st.markdown("""
- 2013-2024: the ETS covers more activities from 2013 on, so earlier years aren't comparable. 2025 isn't fully reported yet.
- Only power plants and factories, no aviation or shipping.
- "Power" = combustion of fuels (also includes boilers in factories). "Industry" = all other activities.
- Above 100% covered for free = more free allowances than emissions.
- EU-27 = the 27 member states added up (UK not included).
- Correlation is not causation: industry also has fewer low-carbon options than power.
""")
st.caption("Andrea Carlo Cerri · Data: European Environment Agency")
