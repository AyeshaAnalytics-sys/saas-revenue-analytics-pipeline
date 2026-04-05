-- ============================================================
-- DISH Data Analytics Case Study — SQL Analysis
-- Author: Ayesha Siddiqha
-- Dialect: DuckDB
-- Executed via: python generate_metrics.py
-- Tables:  users | subscriptions | events
-- ============================================================
-- All queries in this file are executed by generate_metrics.py
-- against dish.duckdb.
-- ============================================================


-- ============================================================
-- Q1: Monthly Active Users (MAU)
-- ============================================================
-- Definition: A user is counted as Monthly Active if user
-- triggered at least one feature_used event within the
-- calendar month. Login events are excluded because a login
-- alone indicates session initiation, not meaningful product
-- engagement. Counting logins would inflate MAU and mask
-- users who open the app but do nothing.
--
-- Trade-offs:
--   + Signals genuine product value extraction
--   - Users who derive value from read-only views (no events
--     fired) would be undercounted if event tracking is sparse
--   - Depends on event instrumentation completeness
-- ============================================================

SELECT
    strftime(DATE_TRUNC('month', event_timestamp)::DATE, '%Y-%m') AS month,
    COUNT(DISTINCT user_id) AS mau
FROM events
WHERE event_type = 'feature_used'
GROUP BY DATE_TRUNC('month', event_timestamp)
ORDER BY 1;


-- ============================================================
-- Q2: Monthly Recurring Revenue (MRR) by Month and Plan Type
-- ============================================================
-- A subscription is active in month M if:
--   start_date <= month_end
--   AND (end_date IS NULL OR end_date >= month_start)
--
-- Plan type derived from monthly_price: $20 = basic, $50 = pro
--
-- ROW_NUMBER() deduplicates users with overlapping
-- subscriptions (users 2, 5, 15 re-subscribed mid-dataset).
-- Highest-price active sub per user per month is kept —
-- prevents double-counting revenue.
--
-- calendar_months uses range() — dynamic, derives the
-- date range from MIN/MAX subscription start dates.
-- Adding new months to the dataset automatically extends the calendar.
-- ============================================================

WITH calendar_months AS (
    SELECT
        DATE_TRUNC('month', s.range_date)::DATE AS month_start,
        (DATE_TRUNC('month', s.range_date)
         + INTERVAL '1 month' - INTERVAL '1 day')::DATE AS month_end,
        strftime(DATE_TRUNC('month', s.range_date)::DATE, '%Y-%m') AS month
    FROM range(
        (SELECT DATE_TRUNC('month', MIN(start_date)) FROM subscriptions),
        (SELECT DATE_TRUNC('month', MAX(start_date))
                + INTERVAL '1 month' FROM subscriptions),
        INTERVAL '1 month'
    ) AS s(range_date)
),

active_subs AS (
    SELECT
        cm.month,
        s.user_id,
        s.monthly_price,
        CASE WHEN s.monthly_price = 50 THEN 'pro' ELSE 'basic' END AS plan_type
    FROM calendar_months cm
    JOIN subscriptions s
        ON  s.start_date <= cm.month_end
        AND (s.end_date IS NULL OR s.end_date >= cm.month_start)
),

ranked_subs AS (
    SELECT *,
        ROW_NUMBER() OVER (
            PARTITION BY month, user_id
            ORDER BY monthly_price DESC
        ) AS rn
    FROM active_subs
)

SELECT
    month,
    plan_type,
    COUNT(DISTINCT user_id) AS active_subscriptions,
    SUM(monthly_price) AS mrr
FROM ranked_subs
WHERE rn = 1
GROUP BY month, plan_type
ORDER BY month, plan_type;


-- ============================================================
-- Q3: Monthly Churn Rate
-- ============================================================
-- Churn definition: a subscription whose end_date falls
-- within month M (i.e. the subscription ended that month).
--
-- Denominator: subscriptions active at the START of month M:
--   start_date < month_start
--   AND (end_date IS NULL OR end_date >= month_start)
-- Standard SaaS convention — you can only churn what you
-- held entering the month.
--
-- January excluded: no subscriptions existed before January
-- so the denominator is zero — a churn rate is undefined.
--
-- Limitations:
--   - Voluntary vs involuntary churn not distinguishable
--   - Re-subscriptions (users 2, 5, 15) treated as new
--     starts, not recovered churn events
--   - Small sample (n=20) makes rates statistically volatile
-- ============================================================

WITH calendar_months AS (
    SELECT
        DATE_TRUNC('month', s.range_date)::DATE AS month_start,
        (DATE_TRUNC('month', s.range_date)
         + INTERVAL '1 month' - INTERVAL '1 day')::DATE AS month_end,
        strftime(DATE_TRUNC('month', s.range_date)::DATE, '%Y-%m') AS month
    FROM range(
        (SELECT DATE_TRUNC('month', MIN(start_date)) FROM subscriptions),
        (SELECT DATE_TRUNC('month', MAX(start_date))
                + INTERVAL '1 month' FROM subscriptions),
        INTERVAL '1 month'
    ) AS s(range_date)
),

active_at_start AS (
    SELECT
        cm.month,
        COUNT(DISTINCT s.subscription_id) AS active_start_of_month
    FROM calendar_months cm
    JOIN subscriptions s
        ON  s.start_date < cm.month_start
        AND (s.end_date IS NULL OR s.end_date >= cm.month_start)
    GROUP BY cm.month
),

churned AS (
    SELECT
        strftime(DATE_TRUNC('month', end_date)::DATE, '%Y-%m') AS month,
        COUNT(DISTINCT subscription_id) AS churned_count
    FROM subscriptions
    WHERE end_date IS NOT NULL
    GROUP BY DATE_TRUNC('month', end_date)
)

SELECT
    a.month,
    a.active_start_of_month,
    COALESCE(c.churned_count, 0) AS churned,
    ROUND(
        COALESCE(c.churned_count, 0) * 100.0
        / NULLIF(a.active_start_of_month, 0),
        1
    ) AS churn_rate_pct
FROM active_at_start a
LEFT JOIN churned c USING (month)
ORDER BY month;


-- ============================================================
-- Q4: Paid Users Who Are Inactive (At Risk of Churn)
-- ============================================================
-- Paid user  = active subscription (end_date IS NULL or future)
-- Inactive   = no events of any type in the last 30 days
--              relative to MAX(event_timestamp) in dataset = 2023-04-11. 
--
-- Business insight: 10 paying users are not engaging.
-- 4 are on Pro ($50/mo) = $200 immediately at-risk MRR.
-- These are the highest-priority segment for re-engagement
-- before their renewal date.
-- ============================================================

WITH reference_date AS (
    -- In production: replace with CURRENT_DATE
    SELECT MAX(event_timestamp)::DATE AS ref_date
    FROM events
),

active_paid_users AS (
    SELECT DISTINCT user_id
    FROM subscriptions
    WHERE end_date IS NULL
       OR end_date >= (SELECT ref_date FROM reference_date)
),

last_activity AS (
    SELECT
        user_id,
        MAX(event_timestamp)::DATE AS last_event_date
    FROM events
    GROUP BY user_id
)

SELECT
    a.user_id,
    u.plan_type,
    u.country,
    la.last_event_date,
    ((SELECT ref_date FROM reference_date) - la.last_event_date) AS days_inactive
FROM active_paid_users a
JOIN users u               ON a.user_id = u.user_id
LEFT JOIN last_activity la ON a.user_id = la.user_id
WHERE
    la.last_event_date IS NULL
    OR la.last_event_date
       < (SELECT ref_date FROM reference_date) - INTERVAL '30 days'
ORDER BY days_inactive DESC NULLS FIRST;


-- ============================================================
-- Q5 : Signup Cohort Retention Table
-- ============================================================
-- cohort_month : month the user signed up
-- month_number : integer months since signup
--               (0 = signup month, 1 = M+1, …)
-- retention_pct: active_users in that month / cohort_size
-- AGE() + EXTRACT() compute the month offset.
-- ============================================================

WITH cohorts AS (
    SELECT
        user_id,
        DATE_TRUNC('month', signup_date)::DATE AS cohort_month
    FROM users
),

user_activity AS (
    SELECT
        user_id,
        DATE_TRUNC('month', event_timestamp)::DATE AS active_month
    FROM events
    GROUP BY user_id, DATE_TRUNC('month', event_timestamp)
),

cohort_activity AS (
    SELECT
        c.cohort_month,
        ua.active_month,
        COUNT(DISTINCT c.user_id) AS active_users,
        (EXTRACT(YEAR  FROM AGE(ua.active_month::DATE, c.cohort_month)) * 12
         + EXTRACT(MONTH FROM AGE(ua.active_month::DATE, c.cohort_month)))::INTEGER
                                                          AS month_number
    FROM cohorts c
    JOIN user_activity ua ON c.user_id = ua.user_id
    WHERE ua.active_month >= c.cohort_month
    GROUP BY c.cohort_month, ua.active_month
),

cohort_sizes AS (
    SELECT
        cohort_month,
        COUNT(user_id) AS cohort_size
    FROM cohorts
    GROUP BY cohort_month
)

SELECT
    strftime(ca.cohort_month, '%Y-%m') AS cohort_month,
    cs.cohort_size,
    ca.month_number,
    ca.active_users,
    ROUND(ca.active_users * 100.0 / cs.cohort_size, 1) AS retention_pct
FROM cohort_activity ca
JOIN cohort_sizes cs ON ca.cohort_month = cs.cohort_month
ORDER BY ca.cohort_month, ca.month_number;
