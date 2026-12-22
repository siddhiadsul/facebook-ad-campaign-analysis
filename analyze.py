import pandas as pd
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

df = pd.read_csv("facebook_clean.csv")

def summarize(column):
    # Step 1: ADD UP the raw numbers for each group
    g = df.groupby(column).agg(
        ads=("ad_id", "count"),
        impressions=("Impressions", "sum"),
        clicks=("Clicks", "sum"),
        spent=("Spent", "sum"),
        enquiries=("Total_Conversion", "sum"),
        purchases=("Approved_Conversion", "sum"),
    ).reset_index()

    # Step 2: THEN divide, using the totals
    g["CTR_%"] = (g["clicks"] / g["impressions"] * 100).round(3)
    g["CPC"] = (g["spent"] / g["clicks"]).round(2)
    g["CPM"] = (g["spent"] / g["impressions"] * 1000).round(2)
    g["cost_per_enquiry"] = (g["spent"] / g["enquiries"]).round(2)
    g["cost_per_purchase"] = (g["spent"] / g["purchases"]).round(2)
    g["enquiry_to_purchase_%"] = (g["purchases"] / g["enquiries"] * 100).round(1)
    g["spent"] = g["spent"].round(0)
    return g

for col in ["xyz_campaign_id", "age", "gender"]:
    result = summarize(col)
    print(f"\n=== By {col} ===")
    print(result)
    result.to_csv(f"summary_by_{col}.csv", index=False)