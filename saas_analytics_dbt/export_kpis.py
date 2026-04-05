import duckdb
import os

# connect to the warehouse
con = duckdb.connect("dev.duckdb")

tables = [
    "mrr",
    "arr",
    "churn_rate",
    "customer_ltv",
    "nrr"
]

# create export folder if missing
os.makedirs("saas_analytics_dbt/exports", exist_ok=True)

for table in tables:
    df = con.execute(f"SELECT * FROM {table}").df()
    df.to_csv(f"saas_analytics_dbt/exports/{table}.csv", index=False)

print("KPI tables exported successfully.")