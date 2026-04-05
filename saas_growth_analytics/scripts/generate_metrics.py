"""
generate_metrics.py
-------------------
Runs all 5 SQL queries against dish.duckdb and:
  1. Prints results to the console (formatted tables)
  2. Exports one CSV per metric to ./data/

Usage:
    python generate_metrics.py

Prerequisites:
    python load_data.py  →  creates dish.duckdb

Output files in ./data/:
    mau.csv
    mrr.csv
    mrr_total.csv
    churn.csv
    inactive_paid.csv
    cohort_retention.csv

Key DuckDB advantage over SQLite:
    The calendar CTE uses range() + DATE_TRUNC() — fully dynamic.
    Adding new months to the dataset requires zero SQL changes.
"""

import duckdb
import csv
from pathlib import Path

DB_FILE    = Path("database/dish.duckdb")
OUTPUT_DIR = Path("data")

# ── SQL Queries (DuckDB dialect) ───────────────────────────────────────────────
#
# calendar_months CTE — used in Q2, Q3:
#   Derives the date range directly from the subscriptions table.
#   range() generates one timestamp per month; DATE_TRUNC rounds to
#   the 1st of each month.  Adding a new month of data automatically
#   extends the calendar — no hardcoding needed.
#
#   month_start : first day of month  (DATE)
#   month_end   : last day of month   (DATE)  — used for subscription overlap
#   month       : 'YYYY-MM' label     (VARCHAR) — used for grouping + display
# ──────────────────────────────────────────────────────────────────────────────

CALENDAR_CTE = """
    calendar_months AS (
        SELECT
            DATE_TRUNC('month', s.range_date)::DATE                              AS month_start,
            (DATE_TRUNC('month', s.range_date) + INTERVAL '1 month'
             - INTERVAL '1 day')::DATE                                           AS month_end,
            strftime(DATE_TRUNC('month', s.range_date)::DATE, '%Y-%m')          AS month
        FROM range(
            (SELECT DATE_TRUNC('month', MIN(start_date))        FROM subscriptions),
            (SELECT DATE_TRUNC('month', MAX(start_date))
                    + INTERVAL '1 month'                         FROM subscriptions),
            INTERVAL '1 month'
        ) AS s(range_date)
    )
"""

# ── Q1: Monthly Active Users ───────────────────────────────────────────────────
SQL_MAU = """
-- Definition: user triggered ≥1 feature_used event in the calendar month.
-- Login events excluded — they signal session start, not product engagement.
SELECT
    strftime(DATE_TRUNC('month', event_timestamp)::DATE, '%Y-%m') AS month,
    COUNT(DISTINCT user_id)                                        AS mau
FROM events
WHERE event_type = 'feature_used'
GROUP BY DATE_TRUNC('month', event_timestamp)
ORDER BY 1;
"""

# ── Q2: MRR by Month and Plan Type ────────────────────────────────────────────
SQL_MRR = f"""
-- A subscription is active in month M if:
--   start_date <= month_end  AND  (end_date IS NULL OR end_date >= month_start)
--
-- ROW_NUMBER() deduplicates users with overlapping subscriptions —
-- the highest-price active subscription per user per month is kept.
-- This prevents double-counting users who re-subscribed mid-dataset.
WITH {CALENDAR_CTE},

active_subs AS (
    SELECT
        cm.month,
        cm.month_start,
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
    SUM(monthly_price)      AS mrr
FROM ranked_subs
WHERE rn = 1
GROUP BY month, plan_type
ORDER BY month, plan_type;
"""

# ── Q2 rollup: Total MRR per month ────────────────────────────────────────────
SQL_MRR_TOTAL = f"""
WITH {CALENDAR_CTE},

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
    SUM(monthly_price)                                                AS total_mrr,
    SUM(CASE WHEN plan_type = 'basic' THEN monthly_price ELSE 0 END) AS basic_mrr,
    SUM(CASE WHEN plan_type = 'pro'   THEN monthly_price ELSE 0 END) AS pro_mrr
FROM ranked_subs
WHERE rn = 1
GROUP BY month
ORDER BY month;
"""

# ── Q3: Monthly Churn Rate ─────────────────────────────────────────────────────
SQL_CHURN = f"""
-- Churn definition: subscription whose end_date falls within month M.
-- Denominator: subscriptions active at the START of month M
--   (start_date < month_start AND end_date IS NULL OR end_date >= month_start)
-- Standard SaaS convention: you can only churn what you held entering the month.
WITH {CALENDAR_CTE},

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
        COUNT(DISTINCT subscription_id)                         AS churned_count
    FROM subscriptions
    WHERE end_date IS NOT NULL
    GROUP BY DATE_TRUNC('month', end_date)
)

SELECT
    a.month,
    a.active_start_of_month,
    COALESCE(c.churned_count, 0)                                         AS churned,
    ROUND(
        COALESCE(c.churned_count, 0) * 100.0
        / NULLIF(a.active_start_of_month, 0),
        1
    )                                                                     AS churn_rate_pct
FROM active_at_start a
LEFT JOIN churned c USING (month)
ORDER BY month;
"""

# ── Q4: Inactive Paid Users ────────────────────────────────────────────────────
SQL_INACTIVE_PAID = """
-- Paid user  : active subscription (end_date IS NULL or in the future)
-- Inactive   : no events of any type in the last 30 days
-- Reference  : MAX(event_timestamp) in dataset — swap for CURRENT_DATE in prod.
--
-- julianday() replaced by DuckDB native date subtraction (returns INTEGER days).
WITH reference_date AS (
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
    OR la.last_event_date < (SELECT ref_date FROM reference_date) - INTERVAL '30 days'
ORDER BY days_inactive DESC NULLS FIRST;
"""

# ── Q5 (Stretch): Cohort Retention ────────────────────────────────────────────
SQL_COHORT = """
-- cohort_month  : month the user signed up
-- month_number  : months since signup  (0 = signup month, 1 = M+1, …)
-- retention_pct : % of cohort still active in that month
--
-- AGE() + EXTRACT() replace the strftime integer arithmetic needed in SQLite.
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
        COUNT(DISTINCT c.user_id)                        AS active_users,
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
    strftime(ca.cohort_month, '%Y-%m')   AS cohort_month,
    cs.cohort_size,
    ca.month_number,
    ca.active_users,
    ROUND(ca.active_users * 100.0 / cs.cohort_size, 1) AS retention_pct
FROM cohort_activity ca
JOIN cohort_sizes cs ON ca.cohort_month = cs.cohort_month
ORDER BY ca.cohort_month, ca.month_number;
"""

# ── Query registry ─────────────────────────────────────────────────────────────
QUERIES = [
    ("Q1 — MAU",              SQL_MAU,           "mau.csv"),
    ("Q2 — MRR by plan",      SQL_MRR,           "mrr.csv"),
    ("Q2 — MRR total rollup", SQL_MRR_TOTAL,     "mrr_total.csv"),
    ("Q3 — Churn rate",       SQL_CHURN,         "churn.csv"),
    ("Q4 — Inactive paid",    SQL_INACTIVE_PAID, "inactive_paid.csv"),
    ("Q5 — Cohort retention", SQL_COHORT,        "cohort_retention.csv"),
]

# ── Helpers ────────────────────────────────────────────────────────────────────

def print_table(label: str, headers: list, rows: list) -> None:
    print(f"\n{'═' * 62}")
    print(f"  {label}")
    print(f"{'═' * 62}")
    if not rows:
        print("  (no rows returned)")
        return
    widths = [
        max(len(str(h)), max((len(str(r[i])) for r in rows), default=0))
        for i, h in enumerate(headers)
    ]
    fmt = "  " + "  ".join(f"{{:<{w}}}" for w in widths)
    print(fmt.format(*headers))
    print("  " + "  ".join("─" * w for w in widths))
    for row in rows:
        print(fmt.format(*[str(v) if v is not None else "NULL" for v in row]))


def export_csv(filepath: Path, headers: list, rows: list) -> None:
    filepath.parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter=',')
        writer.writerow(headers)
        writer.writerows(rows)
    print(f"  → saved to {filepath}")


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    if not DB_FILE.exists():
        raise FileNotFoundError(
            f"'{DB_FILE}' not found. Run load_data.py first."
        )

    conn = duckdb.connect(str(DB_FILE), read_only=True)
    print(f"\nConnected to '{DB_FILE}'  (read-only)")
    print(f"Exporting CSVs to './{OUTPUT_DIR}/'\n")

    for label, sql, csv_name in QUERIES:
        rel     = conn.execute(sql)
        headers = [d[0] for d in rel.description]
        rows    = rel.fetchall()

        print_table(label, headers, rows)
        export_csv(OUTPUT_DIR / csv_name, headers, rows)

    conn.close()
    print(f"\n{'═' * 62}")
    print("  All metrics generated successfully.")
    print(f"  CSVs ready in './{OUTPUT_DIR}/' — load into Tableau.")
    print(f"{'═' * 62}\n")


if __name__ == "__main__":
    main()
