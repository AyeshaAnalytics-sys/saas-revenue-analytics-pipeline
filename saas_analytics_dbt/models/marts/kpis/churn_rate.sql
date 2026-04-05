{{ config(materialized='table') }}

WITH monthly_subscriptions AS (

    SELECT

        DATE_TRUNC('month', start_date) AS subscription_month,

        COUNT(DISTINCT subscription_id) AS total_subscriptions,

        COUNT(DISTINCT CASE 
            WHEN status = 'cancelled' THEN subscription_id 
        END) AS churned_subscriptions

    FROM {{ ref('fact_subscription_revenue') }}

    GROUP BY 1

)

SELECT

    subscription_month,

    total_subscriptions,

    churned_subscriptions,

    CASE
        WHEN total_subscriptions = 0 THEN 0
        ELSE churned_subscriptions * 1.0 / total_subscriptions
    END AS churn_rate

FROM monthly_subscriptions

ORDER BY subscription_month