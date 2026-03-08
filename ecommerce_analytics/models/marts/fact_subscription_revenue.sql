{{ config(materialized='table',
    unique_key='subscription_id') }}

SELECT

    s.subscription_id,
    s.customer_id,
    c.country,
    c.acquisition_channel,

    s.plan_id,
    p.plan_name,
    p.plan_tier,

    s.start_date,
    s.end_date,
    s.status,

    p.monthly_price,
    s.discount_percent,

    ROUND(p.monthly_price * (1 - s.discount_percent / 100),2) AS effective_monthly_price,

    pay.payment_date,
    pay.amount,
    pay.payment_status,
    pay.payment_method

FROM {{ ref('stg_subscriptions') }} s

LEFT JOIN {{ ref('stg_customers') }} c
    ON s.customer_id = c.customer_id

LEFT JOIN {{ ref('stg_plans') }} p
    ON s.plan_id = p.plan_id

LEFT JOIN {{ ref('stg_payments') }} pay
    ON s.subscription_id = pay.subscription_id

{% if is_incremental() %}

WHERE payment_date > (
    SELECT MAX(payment_date)
    FROM {{ this }}
)

{% endif %}