SELECT
    plan_id,
    plan_name,
    plan_tier,
    monthly_price
FROM read_csv_auto('../data/plans.csv')