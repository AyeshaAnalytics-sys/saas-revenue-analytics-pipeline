SELECT
    payment_id,
    subscription_id,
    payment_date,
    amount,
    payment_status,
    payment_method,
    currency,
    country
FROM read_csv_auto('../data/payments.csv')