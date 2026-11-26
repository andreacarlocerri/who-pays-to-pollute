# 🏭 Who Pays to Pollute? The EU Emissions Trading System, 2013–2024

In the **EU Emissions Trading System (ETS)**, power plants and factories must hand in one allowance for every tonne of CO₂ they emit. Power plants mostly **buy** their allowances. Heavy industry mostly gets them **for free**, to protect it from competition outside the EU.

This project uses 12 years of official EEA data for all 27 EU countries to ask: **who actually pays, and who actually cuts?**

## Key findings

**1. Germany cut its ETS emissions by 43%, and power plants did almost all of it.**
German emissions fell from 481 Mt CO₂e (2013) to 273 Mt (2024), a bit faster than the EU-27 (−39%). Power plants cut by 52%; industry by only 18%. Power made **90% of Germany's total cut**. Germany is still more than a quarter of all EU ETS emissions.

![Power vs industry](images/1_power_vs_industry.png)

**2. Power pays. Heavy industry gets most of it for free.**
In 2024, free allowances covered only **7%** of German power emissions, but **81%** of chemicals & refining, **95%** of cement & minerals and **135%** of metals emissions. Across the EU, industry received free allowances equal to **90–113% of its emissions in every year** from 2013 to 2024.

![Free share by sector](images/2_free_share_germany.png)

**3. German metals got 148 Mt more free allowances than they emitted.**
Added up over 2013–2024, German iron, steel and aluminium producers received 148 Mt CO₂e more free allowances than their emissions: the largest surplus of any country and sector in the EU, 2.5× Italy's metals sector, and 36% of the EU-wide metals surplus.

![Top surpluses](images/3_surplus_top10.png)

**4. Sectors that got more for free tended to cut less.**
Across 90 country–sector pairs, the share of emissions covered for free and the change in emissions are moderately correlated (r = 0.32). This is a correlation, not proof of cause: industry also has fewer ready low-carbon options than power.

![Free share vs change](images/4_free_vs_change.png)

## Interactive app
The Streamlit app lets you explore every EU-27 country: pick a **country**, **compare** it with others and filter **sectors**. It shows 4 KPI cards and 5 tabs: emissions trend (indexed or absolute), sectors, free allowances (incl. the pays-vs-cuts bubble chart), an **EU map with a league table**, and the data with a CSV download.

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Data
European Environment Agency (EEA), *EU ETS data from the Union Registry*, by country, activity and year. Downloaded from the GitHub mirror [datasets/eu-emissions-trading-system](https://github.com/datasets/eu-emissions-trading-system) because the EEA download server was unreachable. Original: [EEA Datahub](https://www.eea.europa.eu/en/datahub/datahubitem-view/98f04097-26de-4fca-86c4-63834818c0c0). Re-use permitted with acknowledgement of the source ([EEA data policy](https://www.eea.europa.eu/legal/copyright)).

## Method and caveats
- **2013–2024:** the ETS started covering more activities in 2013 (Phase 3), so earlier years are not comparable. 2025 is left out because several countries had not finished reporting when the data was published.
- **Power plants and factories only:** aviation and shipping are left out.
- **"Power"** = the activity *combustion of fuels*, which also includes boilers at factories. **"Industry"** = all other activities, in 4 sector groups.
- **Above 100% covered for free** means a sector got more free allowances than it emitted.
- **EU-27** = the 27 current member states added up; UK, Norway, Iceland, Liechtenstein and Northern Ireland left out in all years.
- **Check:** our totals match the EEA's own totals for Germany and the EU-27 in every year.

## Project structure
```
data/raw/eu-ets.csv              original EEA data (unchanged)
data/clean/ets_clean.csv         tidy table: year × country (+EU-27) × sector group
notebooks/01_data_check.ipynb    first look at the raw data, go / no-go
notebooks/02_cleaning.ipynb      filtering, sector groups, EU-27 total, checks
notebooks/03_analysis.ipynb      answers + README charts
app.py                           Streamlit app
images/                          charts used in this README
```

## Tools
Python · pandas · Plotly · Streamlit · Matplotlib

## Author
Andrea Carlo Cerri: former Senior ESG Research Analyst, Data Analytics (Ironhack Berlin, 2026)
[LinkedIn](https://www.linkedin.com/in/andrea-carlo-cerri)
