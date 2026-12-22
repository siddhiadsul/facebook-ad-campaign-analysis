# Facebook Ad Campaign Analysis

An end-to-end analysis of 1,143 Facebook ads: data checking, SQL, metrics, rule-based budget recommendations and an interactive dashboard.

**Live dashboard:** https://facebook-ad-campaign-analysisgit-n5gbnnrwjjeigxguvlxyg2.streamlit.app/

![Dashboard](dashboard.png)

## The problem

Advertisers spread money across campaigns and audiences, but it's hard to see where that money is wasted. This project answers three questions:

1. Which campaigns are cheapest and most expensive per purchase?
2. Which audiences (age, gender) convert at the lowest cost?
3. Where should budget be reviewed or tested?

## Data

Kaggle: [Sales Conversion Optimization](https://www.kaggle.com/datasets/loveall/clicks-conversion-tracking) by Gokagglers. It has 1,143 ads from an anonymous company across 3 campaigns (916, 936, 1178).

| Column | Meaning |
|---|---|
| `Impressions`, `Clicks` | Times the ad was shown and clicked |
| `Spent` | Money paid (currency not stated) |
| `Total_Conversion` | People who enquired |
| `Approved_Conversion` | People who bought |
| `age`, `gender`, `interest` | Audience targeted (interest is an unlabelled code) |

The data has no revenue column, so I measure **cost per purchase** instead of ROAS.

## Method

1. **Checked the data** for duplicates, blanks, negative spend and impossible values. Found 71 ads with purchases but no recorded click and flagged them instead of deleting them.
2. **Calculated metrics from group totals** (sum first, then divide) so small ads can't distort the ratios: CTR, CPC, CPM, cost per enquiry and cost per purchase.
3. **Verified in SQL (SQLite)** using `GROUP BY` and `HAVING`. All results matched the pandas calculations.
4. **Checked campaign x age** to make sure the age pattern wasn't caused by campaign mix.
5. **Wrote recommendation rules** and built a Streamlit dashboard.

## Key findings

| Campaign | Spend share | Purchases | Cost per purchase |
|---|---|---|---|
| 916 | 0.3% | 24 | 6.24 |
| 936 | 4.9% | 183 | 15.81 |
| 1178 | 94.8% | 872 | 63.83 |

- Campaign 1178 took about 95% of the spend and costs about 4x more per purchase than campaign 936.
- Cost per purchase rises with age: 30.88 (30-34) to 99.76 (45-49). The same pattern holds inside campaigns 936 and 1178.
- Men were cheaper per purchase than women in all three campaigns (overall 41.44 vs 69.70).

## Recommendation rules

| Rule | Condition | Advice |
|---|---|---|
| 1 | Fewer than 20 purchases | Not enough data |
| 2 | Cost per purchase above 1.25x the overall average | Reduce / review |
| 3 | Cost per purchase below 0.5x the overall average | Scale gradually (test) |
| 4 | Otherwise | Keep / monitor |

Example: campaign 1178 at ages 45-49 holds 32% of the budget at 112.71 per purchase, so it is flagged for review.

## Limitations

- No revenue, so no ROAS. Facebook only, with no dates, so there are no trends over time.
- Facebook decided who saw each ad. These are patterns in past data, not proven causes.
- Campaign 916 is too small for firm conclusions.
- The overall average is dominated by campaign 1178, so "average" really means average for 1178.

## Project structure

```
app.py                              Streamlit dashboard
check.py                            Data checks and cleaning
analyze.py                          Metrics by campaign, age, gender
drilldown.py                        Campaign x age and campaign x gender
recommend.py                        Recommendation rules
load_db.py, queries.py              SQLite database and SQL queries
facebook_clean.csv                  Cleaned data
recommendations_campaign_age.csv    Output of recommend.py
```

## Run locally

```
pip install -r requirements.txt
python -m streamlit run app.py
```

## Tech

Python, pandas, SQL (SQLite), Altair, Streamlit
