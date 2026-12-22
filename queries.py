import sqlite3
import pandas as pd
pd.set_option("display.max_columns", None)
pd.set_option("display.width", 200)

conn = sqlite3.connect("ads.db")

def run(title, sql):
    print(f"\n=== {title} ===")
    print(pd.read_sql_query(sql, conn).to_string(index=False))

run("1. How many ads?", """
    SELECT COUNT(*) AS ads
    FROM ads
""")

run("2. Overall totals", """
    SELECT ROUND(SUM(Spent), 0)          AS spent,
           SUM(Approved_Conversion)      AS purchases,
           ROUND(SUM(Spent) * 1.0 / SUM(Approved_Conversion), 2) AS cost_per_purchase
    FROM ads
""")

run("3. By campaign", """
    SELECT xyz_campaign_id               AS campaign,
           COUNT(*)                      AS ads,
           ROUND(SUM(Spent), 0)          AS spent,
           SUM(Approved_Conversion)      AS purchases,
           ROUND(SUM(Spent) * 1.0 / SUM(Approved_Conversion), 2) AS cost_per_purchase
    FROM ads
    GROUP BY xyz_campaign_id
    ORDER BY cost_per_purchase
""")

run("4. By age group", """
    SELECT age,
           ROUND(SUM(Spent), 0)          AS spent,
           SUM(Approved_Conversion)      AS purchases,
           ROUND(SUM(Spent) * 1.0 / SUM(Approved_Conversion), 2) AS cost_per_purchase
    FROM ads
    GROUP BY age
    ORDER BY age
""")

run("5. Campaign x age, only groups with at least 20 purchases", """
    SELECT xyz_campaign_id               AS campaign,
           age,
           ROUND(SUM(Spent), 0)          AS spent,
           SUM(Approved_Conversion)      AS purchases,
           ROUND(SUM(Spent) * 1.0 / SUM(Approved_Conversion), 2) AS cost_per_purchase
    FROM ads
    GROUP BY xyz_campaign_id, age
    HAVING SUM(Approved_Conversion) >= 20
    ORDER BY cost_per_purchase DESC
""")

run("6. Purchases with no recorded click", """
    SELECT COUNT(*) AS ads_with_no_click_purchase
    FROM ads
    WHERE Clicks = 0 AND Approved_Conversion > 0
""")

conn.close()