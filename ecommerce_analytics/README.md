# Modern E-commerce Revenue Analytics (dbt + DuckDB)

End-to-end analytics pipeline for analyzing **subscription-based e-commerce revenue metrics** using **SQL, dbt, DuckDB, and Python**.

This project demonstrates how modern data teams transform raw operational data into **business-ready KPIs and executive dashboards**.

The pipeline models subscription revenue data and generates insights into:

* Monthly Recurring Revenue (MRR)
* Annual Recurring Revenue (ARR)
* Churn Rate
* Net Revenue Retention (NRR)
* Customer Lifetime Value (LTV)
* Cohort Retention

---

# Project Architecture

Raw CSV Data
↓
DuckDB Analytical Database
↓
dbt Data Transformations (Staging → Core Models → Metrics)
↓
KPI Aggregations
↓
Python Visualizations
↓
Executive KPI Dashboard

---

# Tech Stack

**Data Warehouse**

* DuckDB

**Transformation Layer**

* dbt (data build tool)

**Programming**

* Python
* Pandas

**Visualization**

* Matplotlib

**Data Modeling**

* SQL

---

# Project Structure

```
modern-ecommerce-analytics/
│
├── dashboards/            # Generated KPI visualizations
│
├── data/                  # Raw source datasets
│
├── docs/                  # Architecture and documentation
│
├── ecommerce_analytics/   # dbt project
│   ├── models/
│   │   ├── staging/
│   │   ├── marts/
│   │   │   ├── core/
│   │   │   ├── metrics/
│   │   │   └── kpis/
│   │   └── fact_subscription_revenue.sql
│   │
│   ├── macros/
│   ├── tests/
│   ├── snapshots/
│   └── seeds/
│
├── exports/               # Exported KPI tables
│
├── export_kpis.py         # KPI extraction script
├── inspect_table.py       # DB inspection utility
├── visualize_kpis.py      # KPI visualization script
│
└── README.md
```

---

# Data Sources

The project uses synthetic subscription business data.

Tables include:

### Customers

Customer information including account creation and demographic details.

### Plans

Subscription plans with pricing tiers.

### Subscriptions

Active subscriptions linking customers to plans.

### Payments

Payment transactions tied to subscription billing cycles.

---

# Data Modeling

The dbt project follows a **modern analytics engineering layered architecture**.

### Staging Layer

Cleans and standardizes raw source data.

Examples:

* `stg_customers.sql`
* `stg_payments.sql`
* `stg_plans.sql`
* `stg_subscriptions.sql`

Responsibilities:

* column renaming
* data cleaning
* type casting
* standard schema formatting

---

### Core Model

`fact_subscription_revenue.sql`

Central fact table representing revenue events.

Contains metrics such as:

* subscription revenue
* payment status
* billing timestamps
* customer relationships

---

### Metrics Layer

Derived models that calculate key subscription business metrics:

Examples:

* Monthly Recurring Revenue (MRR)
* Net Revenue Retention
* Revenue Movement
* Churn Events

---

### KPI Layer

Aggregated business metrics designed for dashboards and reporting.

---

# Business Questions Answered

This project helps answer critical subscription business questions:

1. How is **Monthly Recurring Revenue evolving over time?**
2. What is the **customer churn rate?**
3. What is the **Net Revenue Retention trend?**
4. How do different **customer cohorts behave over time?**
5. Which customers generate the **highest lifetime value?**
6. How does revenue change month-to-month?

---

# Example KPI Visualizations

The pipeline generates visualizations including:

* ARR trend
* MRR trend
* MRR movement
* Net Revenue Retention
* Customer LTV distribution
* Cohort retention
* Churn rate
* Executive KPI dashboard

All charts are saved inside:

```
dashboards/
```

---

# Setup Instructions

## 1. Clone the Repository

```
git clone https://github.com/YOUR_USERNAME/modern-ecommerce-analytics.git
cd modern-ecommerce-analytics
```

---

## 2. Create Virtual Environment

```
python -m venv venv
```

Activate environment:

Windows:

```
venv\Scripts\activate
```

Mac/Linux:

```
source venv/bin/activate
```

---

## 3. Install Dependencies

```
pip install -r requirements.txt
```

---

## 4. Run dbt Models

Navigate to the dbt project directory.

```
cd ecommerce_analytics
```

Run transformations:

```
dbt run
```

Run tests:

```
dbt test
```

---

## 5. Generate KPI Visualizations

Return to root directory and run:

```
python visualize_kpis.py
```

This generates visual dashboards saved in:

```
dashboards/
```

---

# Example Metrics Produced

| Metric           | Description                         |
| ---------------- | ----------------------------------- |
| MRR              | Monthly recurring revenue           |
| ARR              | Annual recurring revenue            |
| Churn Rate       | Percentage of customers lost        |
| NRR              | Net revenue retention               |
| LTV              | Customer lifetime value             |
| Cohort Retention | Customer retention by signup cohort |

---

# Why This Project Matters

Modern data teams rely on **analytics engineering workflows** to convert raw operational data into reliable business insights.

This project demonstrates:

* dimensional modeling
* SQL transformations using dbt
* analytics pipeline design
* KPI calculation
* automated reporting
* data visualization

---

# Potential Improvements

Future enhancements could include:

* adding Airflow orchestration
* deploying dashboards with Streamlit
* implementing dbt semantic layer metrics
* building a live BI dashboard
* adding automated data quality monitoring

---

# Author

Ayesha Siddiqha

Data Analyst | Python Developer | SQL Specialist

Experience in building analytics pipelines, automating data workflows, and generating business insights through data.

---
