SELECT
    customer_id,
    signup_date,
    country,
    acquisition_channel,
    company_size,
    industry,
    is_active
FROM read_csv_auto('../data/customers.csv')