# import duckdb

# con = duckdb.connect("dev.duckdb")

# df = con.execute("SELECT * FROM fact_subscription_revenue LIMIT 10").df()

# print(df)

import duckdb

con = duckdb.connect("dev.duckdb")

print(con.execute("""
SELECT
    payment_status,
    status,
    COUNT(*)
FROM fact_subscription_revenue
GROUP BY 1,2
""").fetchdf())