{{ config(materialized='table') }}

SELECT

    revenue_month,

    mrr,

    mrr * 12 AS arr

FROM {{ ref('mrr') }}

ORDER BY revenue_month