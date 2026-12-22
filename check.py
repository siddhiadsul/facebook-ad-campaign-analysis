import pandas as pd
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

df = pd.read_csv("facebook_ads.csv")

print("Duplicate ad_id:", df["ad_id"].duplicated().sum())
print("Duplicate full rows:", df.duplicated().sum())
print("Clicks > Impressions:", (df["Clicks"] > df["Impressions"]).sum())
print("Purchases > Enquiries:", (df["Approved_Conversion"] > df["Total_Conversion"]).sum())
print("Negative spend:", (df["Spent"] < 0).sum())
print("Spent money but 0 clicks:", ((df["Spent"] > 0) & (df["Clicks"] == 0)).sum())
print("Age groups:", sorted(df["age"].unique()))
print("Genders:", df["gender"].unique())
print("Campaigns:", df["xyz_campaign_id"].unique())

# Tidy up
df["Spent"] = df["Spent"].round(2)   # 1.429999948 -> 1.43
df["no_click_purchase"] = (df["Clicks"] == 0) & (df["Approved_Conversion"] > 0)

df.to_csv("facebook_clean.csv", index=False)
print("Saved facebook_clean.csv")