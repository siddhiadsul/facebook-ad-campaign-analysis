import sqlite3
import pandas as pd

df = pd.read_csv("facebook_clean.csv")
df["no_click_purchase"] = df["no_click_purchase"].astype(int)  # True/False -> 1/0

conn = sqlite3.connect("ads.db")          # creates the database file
df.to_sql("ads", conn, if_exists="replace", index=False)   # table named "ads"
conn.close()

print("Loaded", len(df), "rows into table 'ads' in ads.db")