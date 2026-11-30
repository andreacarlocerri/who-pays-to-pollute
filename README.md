# Who Pays to Pollute? The EU Emissions Trading System, 2013-2024

Personal project, November 2026 · Python, pandas, Matplotlib, Streamlit · Data: European Environment Agency

In the EU Emissions Trading System (ETS), power plants and factories need one allowance for every tonne of CO2 they emit. Power plants have to buy almost all of their allowances. Heavy industry gets most of them for free, so it isn't undercut by imports from countries without a carbon price.

I wanted to know: who actually pays, and who actually cuts emissions?

**Why it matters:** under current rules, free allocation is phased out between 2026 and 2034 as the EU's Carbon Border Adjustment Mechanism (CBAM) phases in, and the Commission's July 2026 ETS review proposes to slow that down. Knowing which sectors were shielded, and how much they cut, shows where the carbon price has barely bitten so far.

## Questions
1. How did emissions change from 2013 to 2024, in Germany and in the EU-27?
2. Which sectors drove the change?
3. Who pollutes for free?

## Findings

**Germany cut its ETS emissions by 43%, and almost all of it came from power plants.**
From 481 Mt CO2e in 2013 to 273 Mt in 2024 (EU-27: -39%). Power plants cut 52%, industry 18%. 90% of Germany's cut came from power.

![Power vs industry](images/1_power_vs_industry.png)

**Power pays, heavy industry mostly doesn't.**
In 2024 free allowances covered 7% of German power emissions, but 81% of chemicals and refining, 95% of cement and minerals and 135% of metals. Across the EU, industry got free allowances worth 90-113% of its emissions every year.

![Free share by sector](images/2_free_share_germany.png)

**German metals got 148 Mt more free allowances than they emitted.**
Added up over 2013-2024 this is the biggest surplus of any country and sector in the EU: 2.5 times Italy (second) and 36% of the EU's whole metals surplus.

![Top surpluses](images/3_surplus_top10.png)

**Sectors that got more for free tended to cut less.**
Over 90 country/sector pairs the correlation is moderate and statistically significant (Pearson r = 0.32, p = 0.002; Spearman rho = 0.30). This doesn't prove cause: industry also has fewer low-carbon options than power plants.

![Free share vs change](images/4_free_vs_change.png)

## Streamlit app
You can pick any EU country, compare it with others and filter by sector. Tabs: trend, sectors, free allowances, EU ranking of all 27 countries, data download.

```
pip install -r requirements.txt
streamlit run app.py
```

## Data
European Environment Agency (EEA), EU ETS data from the Union Registry, by country, activity and year ([EEA Datahub](https://www.eea.europa.eu/en/datahub/datahubitem-view/98f04097-26de-4fca-86c4-63834818c0c0)). The EEA download server didn't respond, so I downloaded the same data from the [datasets/eu-emissions-trading-system](https://github.com/datasets/eu-emissions-trading-system) mirror on GitHub.

## Method and limits
- 2013-2024: the ETS covers more activities from 2013 on, so earlier years aren't comparable. 2025 wasn't fully reported yet.
- Only power plants and factories (no aviation, no shipping).
- "Power" = combustion of fuels, which also includes boilers in factories. "Industry" = all other activities, in 4 groups.
- EU-27 = the 27 member states added up (UK not included).
- My totals match the EEA's own totals for Germany and the EU-27 in every year.
- Part of the metals surplus is an accounting effect: steelworks receive free allowances for their waste gases, which are often burned in power plants, where the emissions are reported under combustion. The metals surplus is therefore an upper bound.
- Sector level, not individual plants. Correlation, not causation.

## Files
```
data/raw/eu-ets.csv             raw EEA data
data/clean/ets_clean.csv        clean table: year, country, sector group
notebooks/01_data_check.ipynb   first look at the raw data
notebooks/02_cleaning.ipynb     cleaning
notebooks/03_analysis.ipynb     analysis and charts
app.py                          Streamlit app
images/                         charts for this README
```

Tools: Python, pandas, Matplotlib, Streamlit

Andrea Carlo Cerri · [LinkedIn](https://www.linkedin.com/in/andrea-carlo-cerri)
