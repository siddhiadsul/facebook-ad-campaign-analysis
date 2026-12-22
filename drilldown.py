import pandas as pd
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)
pd.set_option("display.max_rows", None)

df = pd.read_csv("facebook_clean.csv")

def summ(cols):
    g = df.groupby(cols).agg(
        ads=("ad_id", "count"),
        spent=("Spent", "sum"),
        clicks=("Clicks", "sum"),
        purchases=("Approved_Conversion", "sum"),
    ).reset_index()
    g["cost_per_purchase"] = (
        g["spent"] / g["purchases"].replace(0, float("nan"))
    ).round(2)
    g["spent"] = g["spent"].round(0)
    return g

print("\n=== Campaign x Age ===")
print(summ(["xyz_campaign_id", "age"]))

print("\n=== Campaign x Gender ===")
print(summ(["xyz_campaign_id", "gender"]))