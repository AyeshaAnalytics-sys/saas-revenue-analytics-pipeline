{{ config(materialized='table') }}

SELECT

    customer_id,

    SUM(effective_monthly_price) AS lifetime_value,

    COUNT(DISTINCT DATE_TRUNC('month', payment_date)) AS active_months

FROM {{ ref('fact_subscription_revenue') }}

WHERE payment_status = 'success'

GROUP BY customer_id