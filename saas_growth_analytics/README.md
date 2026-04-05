# SaaS Growth Analytics (SQL + DuckDB + Tableau)

## Overview

This project analyzes a subscription-based SaaS dataset to evaluate **user engagement, revenue performance, churn behavior, and retention patterns**.

It follows a real-world **Data Analyst workflow**, transforming raw data into business metrics and visual insights.

---

## Objective

To answer key business questions:

* How is user engagement evolving over time?
* What is the Monthly Recurring Revenue (MRR)?
* What is the customer churn rate?
* Which users are at risk of churn?
* How do customer cohorts retain over time?

---

## Tech Stack

* DuckDB (analytical database)
* SQL (core analysis)
* Python (data ingestion & automation)
* Tableau (dashboard & visualization)

---

## Data Pipeline

Excel Data → DuckDB → SQL Analysis → CSV Outputs → Tableau Dashboard

---

## Project Structure

```
saas_growth_analytics/

├── data/
│   ├── raw/
│   ├── churn.csv
│   ├── cohort_retention.csv
│   ├── inactive_paid.csv
│   ├── mau.csv
│   ├── mrr.csv
│   └── mrr_total.csv
│
├── database/
│   └── dish.duckdb
│
├── scripts/
│   ├── load_data.py
│   └── generate_metrics.py
│
├── sql/
│   └── analysis.sql
│
├── tableau/
│   └── subscription_analytics_dashboard.twbx
│
├── requirements.txt
└── README.md
```

---

## Key Metrics

* Monthly Active Users (MAU)
* Monthly Recurring Revenue (MRR)
* Revenue Breakdown (Basic vs Pro)
* Customer Churn Rate
* Inactive Paid Users (Churn Risk)
* Cohort Retention

---

## Key Insights

### Revenue & Growth

* Revenue is primarily driven by active subscriptions
* Growth depends on maintaining consistent user engagement

### Churn Behavior

* Churn directly impacts revenue stability
* Monthly spikes indicate periods of customer loss

### At-Risk Customers

* Several paying users show no activity in the last 30 days
* High-value users in this group represent immediate revenue risk

### Retention Patterns

* Retention declines as cohorts age
* Early user engagement is critical for long-term retention

---

## Dashboard

The Tableau dashboard is available in:

`tableau/subscription_analytics_dashboard.twbx`

It visualizes:

* User engagement (MAU)
* Revenue trends (MRR)
* Churn patterns
* Cohort retention

To view:

1. Download the `.twbx` file
2. Open in Tableau Desktop or Tableau Public

---

## How to Run

### 1. Load Data

```
python scripts/load_data.py
```

### 2. Generate Metrics

```
python scripts/generate_metrics.py
```

Outputs will be saved in:

```
data/
```

---

## Skills Demonstrated

* Advanced SQL (window functions, cohort analysis, date logic)
* Business Metrics (MRR, churn, retention)
* Data Modeling (subscription lifecycle)
* Python Automation (data pipelines)
* Data Visualization (Tableau dashboards)

---

## Why This Project Matters

This project reflects real-world responsibilities of:

* Data Analyst
* Product Analyst
* Business Intelligence Analyst

It demonstrates the ability to:

* Define and compute business metrics correctly
* Analyze user behavior and revenue trends
* Translate data into actionable insights

---

## Author

Ayesha Siddiqha
Data Analyst | SQL | Python | Analytics
