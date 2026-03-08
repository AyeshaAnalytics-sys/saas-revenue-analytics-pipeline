# Modern E-commerce Revenue Analytics (dbt + DuckDB)

End-to-end analytics pipeline for analyzing **subscription-based SaaS / e-commerce revenue metrics** using **SQL, dbt, DuckDB, and Python**.

This project demonstrates how modern analytics teams transform **raw operational data into business-ready KPIs and executive dashboards**.

The pipeline models subscription revenue data and produces insights into:

* Monthly Recurring Revenue (MRR)
* Annual Recurring Revenue (ARR)
* Customer Churn Rate
* Net Revenue Retention (NRR)
* Customer Lifetime Value (LTV)
* Cohort Retention
* MRR Movement (New / Expansion / Contraction / Churn)

---

# Project Overview

This project demonstrates a modern **Analytics Engineering workflow** applied to a subscription-based business.

Architecture:

Raw Data → DuckDB Warehouse → dbt Transformations → KPI Models → Python Analytics → Executive Dashboards

The project mirrors how modern data teams structure analytics pipelines to ensure **reliable metrics, modular transformations, and scalable reporting**.

---

# Tech Stack

Data Warehouse
• DuckDB

Transformation Layer
• dbt (data build tool)

Programming
• Python
• Pandas

Visualization
• Matplotlib
• Seaborn

Data Modeling
• SQL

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
Python Visualization
↓
Executive KPI Dashboard

---

# Project Structure

modern-ecommerce-analytics/

dashboards/
arr_trend.png
churn_rate.png
cohort_retention.png
customer_ltv_distribution.png
executive_kpi_dashboard.png
mrr_movement.png
mrr_trend.png
nrr_trend.png

data/
customers.csv
payments.csv
plans.csv
subscriptions.csv

docs/
analytics_pipeline_architecture.png
dbt_lineage_diagram.png

ecommerce_analytics/  (dbt project)

models/
staging/
stg_customers.sql
stg_payments.sql
stg_plans.sql
stg_subscriptions.sql

```
marts/  
    core/  
    metrics/  
    kpis/  

fact_subscription_revenue.sql  
```

scripts/
export_kpis.py
inspect_table.py
visualize_kpis.py

exports/

---

# Data Sources

The project uses subscription business datasets.

Tables include:

Customers
Customer metadata and signup information.

Plans
Subscription plan tiers and pricing.

Subscriptions
Active customer subscriptions.

Payments
Billing transactions for subscriptions.

---

# Data Modeling

The dbt project follows a **layered analytics engineering architecture**.

Staging Layer

Cleans and standardizes raw source data.

Examples:

stg_customers.sql
stg_payments.sql
stg_plans.sql
stg_subscriptions.sql

Responsibilities:

• column renaming
• data cleaning
• schema standardisation
• type casting

---

Core Fact Model

fact_subscription_revenue.sql

Central revenue fact table containing:

• subscription revenue
• billing timestamps
• payment records
• customer relationships

---

Metrics Layer

Derived models calculating subscription metrics:

• Monthly Recurring Revenue (MRR)
• Net Revenue Retention
• Revenue movement
• Churn events

---

KPI Layer

Aggregated datasets designed for dashboards and executive reporting.

---

# Business Questions Answered

This project answers key subscription business questions:

1. How is **Monthly Recurring Revenue evolving over time?**
2. What is the **customer churn rate?**
3. What is the **Net Revenue Retention trend?**
4. How do different **customer cohorts behave over time?**
5. Which customers generate the **highest lifetime value?**
6. How does revenue change month-to-month?

---

# Skills Demonstrated

Analytics Engineering

• dbt transformation layers (staging → mart models)
• Modular SQL modelling
• Version-controlled data transformations

Data Engineering

• DuckDB analytical warehouse
• ELT pipeline architecture
• Data validation and transformation

Data Analytics

• SaaS revenue metrics modelling
• Cohort retention analysis
• KPI framework design

Visualization

• Python (Pandas, Matplotlib, Seaborn)
• Automated KPI dashboards

---

# Example Dashboard

![Executive KPI Dashboard](dashboards/executive_kpi_dashboard.png)

---

# Setup Instructions

Clone the repository

git clone https://github.com/YOUR_USERNAME/modern-ecommerce-analytics.git
cd modern-ecommerce-analytics

Create virtual environment

python -m venv venv

Activate environment

Windows
venv\Scripts\activate

Mac / Linux
source venv/bin/activate

Install dependencies

pip install -r requirements.txt

Run dbt models

cd ecommerce_analytics
dbt run

Run tests

dbt test

Generate KPI dashboards

python visualize_kpis.py

Charts will be generated inside:

dashboards/

---

# Example Metrics Produced

MRR — Monthly recurring revenue
ARR — Annual recurring revenue
Churn Rate — percentage of lost customers
NRR — net revenue retention
LTV — customer lifetime value
Cohort Retention — customer retention by signup month

---

# Why This Project

Modern analytics teams rely on **analytics engineering workflows** to transform raw data into reliable business insights.

This project demonstrates:

• SQL-first analytics engineering design
• dbt modelling best practices
• SaaS subscription metrics modelling
• Data warehouse architecture using DuckDB
• Automated KPI visualisation pipelines

The architecture mirrors patterns used by modern data teams in companies such as **Shopify, Stripe, and Airbnb**.

---

# Author

Ayesha Siddiqha
Senior Data Analyst | SQL | Python | BI | Analytics Engineering

Germany
LinkedIn
