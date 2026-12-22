import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Facebook Ad Analysis", layout="wide")

@st.cache_data
def load_data():
    return pd.read_csv("facebook_clean.csv")

df = load_data()
df["campaign"] = df["xyz_campaign_id"].astype(str)

# ---------- Title ----------
st.title("Facebook Ad Campaign Analysis")
st.caption(
    "Data: Kaggle 'Sales Conversion Optimization' (anonymous company). "
    "Currency is not stated. There is no revenue column, so I use "
    "cost per purchase instead of ROAS."
)

# ---------- Filters (left side) ----------
st.sidebar.header("Filters")
all_campaigns = sorted(df["campaign"].unique())
all_ages = sorted(df["age"].unique())
all_genders = sorted(df["gender"].unique())

campaigns = st.sidebar.multiselect("Campaign", all_campaigns, default=all_campaigns)
ages = st.sidebar.multiselect("Age group", all_ages, default=all_ages)
genders = st.sidebar.multiselect("Gender", all_genders, default=all_genders)

f = df[
    df["campaign"].isin(campaigns)
    & df["age"].isin(ages)
    & df["gender"].isin(genders)
]

if f.empty:
    st.warning("No data for this selection. Choose at least one option in each filter.")
    st.stop()

# ---------- Helpers ----------
def safe_div(a, b):
    return a / b if b else float("nan")

def money(x):
    return "n/a" if pd.isna(x) else f"{x:,.2f}"

def group_table(column):
    g = f.groupby(column).agg(
        spent=("Spent", "sum"),
        clicks=("Clicks", "sum"),
        purchases=("Approved_Conversion", "sum"),
    ).reset_index()
    g["cost_per_purchase"] = (
        g["spent"] / g["purchases"].replace(0, float("nan"))
    ).round(2)
    return g

def bar(table, category, value, label):
    chart = (
        alt.Chart(table)
        .mark_bar()
        .encode(
            x=alt.X(f"{category}:N", title=None, sort=None,
                    axis=alt.Axis(labelAngle=0)),
            y=alt.Y(f"{value}:Q", title=label,
                    scale=alt.Scale(zero=True)),
            tooltip=[category, value],
        )
    )
    st.altair_chart(chart, use_container_width=True)

# ---------- Headline numbers ----------
spent = f["Spent"].sum()
impressions = f["Impressions"].sum()
clicks = f["Clicks"].sum()
enquiries = f["Total_Conversion"].sum()
purchases = f["Approved_Conversion"].sum()

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Money spent", f"{spent:,.0f}")
c2.metric("Purchases", f"{purchases:,}")
c3.metric("Cost per purchase", money(safe_div(spent, purchases)))
c4.metric("Cost per click", money(safe_div(spent, clicks)))
c5.metric("CTR %", money(safe_div(clicks, impressions) * 100))

if purchases < 20:
    st.warning(
        "Fewer than 20 purchases in this selection. "
        "The numbers are too small to draw conclusions."
    )
# ---------- Plain-English summary ----------
st.subheader("Summary in plain English")

MIN_PURCHASES = 20

def cheapest_and_dearest(column):
    g = group_table(column)
    g = g[g["purchases"] >= MIN_PURCHASES].dropna(subset=["cost_per_purchase"])
    if len(g) < 2:
        return None
    g = g.sort_values("cost_per_purchase")
    return g.iloc[0], g.iloc[-1]

lines = []

camp = group_table("campaign")
if len(camp) > 1:
    top = camp.sort_values("spent", ascending=False).iloc[0]
    share = top["spent"] / camp["spent"].sum() * 100
    lines.append(
        f"Campaign {top['campaign']} received {share:.0f}% of the money "
        "in this selection."
    )

for column, name in [("campaign", "campaign"),
                     ("age", "age group"),
                     ("gender", "gender")]:
    result = cheapest_and_dearest(column)
    if result:
        low, high = result
        ratio = high["cost_per_purchase"] / low["cost_per_purchase"]
        lines.append(
            f"By {name}, a purchase is cheapest for {low[column]} "
            f"({low['cost_per_purchase']:.2f}) and most expensive for "
            f"{high[column]} ({high['cost_per_purchase']:.2f}), "
            f"about {ratio:.1f} times higher."
        )

if lines:
    st.markdown("\n".join(f"- {line}" for line in lines))
else:
    st.info("Not enough purchases per group (minimum 20) to compare.")

st.caption(
    "Only groups with at least 20 purchases are compared. These are "
    "patterns in past data, not proof of cause."
)
# ---------- Charts ----------
left, right = st.columns(2)

with left:
    st.subheader("Cost per purchase by campaign")
    bar(group_table("campaign"), "campaign", "cost_per_purchase", "Cost per purchase")

with right:
    st.subheader("Cost per purchase by age group")
    bar(group_table("age"), "age", "cost_per_purchase", "Cost per purchase")

left2, right2 = st.columns(2)

with left2:
    st.subheader("Cost per purchase by gender")
    bar(group_table("gender"), "gender", "cost_per_purchase", "Cost per purchase")

with right2:
    st.subheader("Where the money went")
    bar(group_table("campaign"), "campaign", "spent", "Money spent")

# ---------- Funnel ----------
st.subheader("From seeing an ad to buying")
funnel = pd.DataFrame({
    "Step": ["Impressions", "Clicks", "Enquiries", "Purchases"],
    "Total": [impressions, clicks, enquiries, purchases],
})
st.dataframe(funnel, hide_index=True)
st.caption(
    f"Enquiry to purchase rate: {money(safe_div(purchases, enquiries) * 100)}%. "
    "Enquiries can exceed clicks because some conversions have no recorded click."
)

# ---------- Recommendations ----------
st.subheader("Recommendations (campaign x age, from my rules)")
st.caption(
    "Rules: under 20 purchases = not enough data; cost per purchase above "
    "1.25x the overall average = review; below 0.5x = test scaling up. "
    "These are suggestions to test, not guaranteed results."
)
rec = pd.read_csv("recommendations_campaign_age.csv")
st.dataframe(rec, hide_index=True)