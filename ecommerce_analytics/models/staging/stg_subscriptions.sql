SELECT
    subscription_id,
    customer_id,
    plan_id,
    start_date,
    end_date,
    monthly_fee,
    status,
    discount_percent,
    trial_flag
FROM read_csv_auto('../data/subscriptions.csv')