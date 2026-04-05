# SaaS Revenue Analytics Pipeline (dbt + DuckDB)

End-to-end analytics pipeline for analyzing **subscription-based SaaS revenue metrics** using **SQL, dbt, DuckDB, and Python**.

This project demonstrates how modern analytics teams transform **raw operational data into reliable KPIs and business insights**.

---

## Project Objective

To design and implement a scalable analytics workflow that:

* Tracks key SaaS revenue metrics (MRR, ARR, churn, NRR, LTV)
* Identifies revenue risks and growth drivers
* Enables data-driven decision making through dashboards and insights

---

## Key Metrics

* Monthly Recurring Revenue (MRR)
* Annual Recurring Revenue (ARR)
* Customer Churn Rate
* Net Revenue Retention (NRR)
* Customer Lifetime Value (LTV)
* Cohort Retention
* MRR Movement (New, Expansion, Contraction, Churn)

---

## Architecture

Raw Data → DuckDB → dbt Transformations → KPI Models → Python Analytics → Dashboards

This structure reflects a modern **Analytics Engineering workflow** used in production environments.

---

## Tech Stack

**Data Warehouse**

* DuckDB

**Transformation**

* dbt

**Programming**

* Python (Pandas)

**Visualization**

* Matplotlib, Seaborn

**Modeling**

* SQL

---

## Project Structure

```
.
├── saas_analytics_dbt/
│   ├── dashboards/
│   ├── data/
│   ├── exports/
│   ├── insights/
│   ├── logs/
│   │
│   ├── models/
│   │   ├── staging/
│   │   └── marts/
│   │
│   ├── macros/
│   ├── seeds/
│   ├── snapshots/
│   ├── tests/
│   ├── target/
│   │
│   ├── dbt_project.yml
│
├── generate_business_insights.py
├── export_kpis.py
├── dev.duckdb
├── README.md
```

---

## Data Modeling Approach

The dbt project follows a **layered architecture**:

### Staging Layer

* Cleans and standardizes raw data
* Handles type casting and schema consistency

### Core Fact Model

`fact_subscription_revenue`

* Central dataset combining subscriptions, customers, plans, and payments
* Forms the foundation for all metrics

### Metrics Layer

* MRR, churn, revenue movement, retention

### KPI Layer

* Aggregated datasets for dashboards and reporting

---

## Business Insights

* Revenue growth is inconsistent and impacted by churn fluctuations
* Churn spikes directly correlate with revenue decline
* Retention drops significantly after Month 2 (critical churn window)
* Majority of customers have low LTV, while a small segment drives high revenue
* NRR fluctuates around 1, indicating unstable revenue retention

**Key Problem:**
Growth depends heavily on new customer acquisition, while retention limits sustainable revenue.

**Recommendations:**

* Improve onboarding experience (first 2 months critical)
* Focus on retention and churn reduction strategies
* Target high-value customer segments for expansion

---

## Example Dashboard

![Executive KPI Dashboard](saas_analytics_dbt/dashboards/executive_kpi_dashboard.png)

---

## Setup Instructions

Clone repository:

```
git clone https://github.com/YOUR_USERNAME/saas-revenue-analytics.git
cd saas-revenue-analytics
```

Create environment:

```
python -m venv venv
```

Activate:

```
# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

Install dependencies:

```
pip install -r requirements.txt
```

Run dbt models:

```
cd saas_analytics_dbt
dbt run
dbt test
```

Generate KPIs and dashboards:

```
cd ..
python export_kpis.py
python generate_business_insights.py
```

---

## Skills Demonstrated

* Analytics Engineering (dbt, modular SQL modeling)
* Data Modeling (fact tables, KPI layers)
* Data Engineering (DuckDB, ELT workflows)
* Business Analytics (SaaS metrics, cohort analysis)
* Data Visualization (Python dashboards)

---

## Why This Project Matters

This project reflects real-world responsibilities of:

* Data Analyst
* Analytics Engineer
* Business Intelligence Analyst

It demonstrates the ability to:

* Build scalable data models
* Translate data into business insights
* Design decision-ready dashboards

---

## Author

Ayesha Siddiqha
Senior Data Analyst | SQL | Python | Analytics Engineering
