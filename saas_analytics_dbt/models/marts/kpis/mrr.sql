{{ config(materialized='table') }}

SELECT

    DATE_TRUNC('month', payment_date) AS revenue_month,

    SUM(effective_monthly_price) AS mrr

FROM {{ ref('fact_subscription_revenue') }}

WHERE payment_status = 'success'
AND status = 'active'

GROUP BY 1
ORDER BY 1