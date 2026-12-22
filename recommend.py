import pandas as pd
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 220)
pd.set_option("display.max_rows", None)

df = pd.read_csv("facebook_clean.csv")

total_spent = df["Spent"].sum()
overall = total_spent / df["Approved_Conversion"].sum()
print("Overall cost per purchase:", round(overall, 2))

MIN_PURCHASES = 20   # Rule 1
HIGH = 1.25          # Rule 2
LOW = 0.5            # Rule 3

def advise(row):
    if row["purchases"] < MIN_PURCHASES:
        return "NOT ENOUGH DATA"
    if row["cost_per_purchase"] > overall * HIGH:
        return "REDUCE / REVIEW"
    if row["cost_per_purchase"] < overall * LOW:
        return "SCALE GRADUALLY (test)"
    return "KEEP / MONITOR"

def build(cols):
    g = df.groupby(cols).agg(
        ads=("ad_id", "count"),
        spent=("Spent", "sum"),
        purchases=("Approved_Conversion", "sum"),
    ).reset_index()
    g["budget_share_%"] = (g["spent"] / total_spent * 100).round(1)
    g["cost_per_purchase"] = (
        g["spent"] / g["purchases"].replace(0, float("nan"))
    ).round(2)
    g["advice"] = g.apply(advise, axis=1)
    g["spent"] = g["spent"].round(0)
    return g

for cols, name in [(["xyz_campaign_id", "age"], "campaign_age"),
                   (["xyz_campaign_id", "gender"], "campaign_gender")]:
    result = build(cols)
    print(f"\n=== {name} ===")
    print(result)
    result.to_csv(f"recommendations_{name}.csv", index=False)