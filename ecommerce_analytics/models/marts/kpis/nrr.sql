{{ config(materialized='table') }}

WITH monthly_revenue AS (

SELECT

    customer_id,
    DATE_TRUNC('month', payment_date) AS revenue_month,
    SUM(effective_monthly_price) AS revenue

FROM {{ ref('fact_subscription_revenue') }}

WHERE payment_status = 'success'

GROUP BY 1,2

),

previous_month AS (

SELECT
    customer_id,
    revenue_month,
    revenue,

    LAG(revenue) OVER (
        PARTITION BY customer_id
        ORDER BY revenue_month
    ) AS previous_revenue

FROM monthly_revenue

)

SELECT

    revenue_month,

    SUM(revenue) /
    NULLIF(SUM(previous_revenue),0) AS net_revenue_retention

FROM previous_month

WHERE previous_revenue IS NOT NULL

GROUP BY 1