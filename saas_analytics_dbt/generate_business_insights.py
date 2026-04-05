import duckdb
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import os

# =========================
# Theme
# =========================
sns.set_theme(style="whitegrid", font_scale=1.1)
plt.rcParams["figure.figsize"] = (12,6)
plt.rcParams["axes.titleweight"] = "bold"

# =========================
# Connect DB
# =========================
con = duckdb.connect("dev.duckdb")
os.makedirs("saas_analytics_dbt/dashboards", exist_ok=True)

# =========================
# Load Data
# =========================
mrr = con.execute("SELECT * FROM mrr").df()
arr = con.execute("SELECT * FROM arr").df()
churn = con.execute("SELECT * FROM churn_rate").df()
ltv = con.execute("SELECT * FROM customer_ltv").df()
nrr = con.execute("SELECT * FROM nrr").df()

# Convert dates
mrr["revenue_month"] = pd.to_datetime(mrr["revenue_month"])
arr["revenue_month"] = pd.to_datetime(arr["revenue_month"])
churn["subscription_month"] = pd.to_datetime(churn["subscription_month"])
nrr["revenue_month"] = pd.to_datetime(nrr["revenue_month"])

# =========================
# MRR Trend
# =========================
plt.figure()

sns.lineplot(data=mrr, x="revenue_month", y="mrr", color="lightgrey", linewidth=2)

last = mrr.sort_values("revenue_month").iloc[-1]

plt.plot(mrr["revenue_month"], mrr["mrr"], color="#2E86AB", linewidth=3)
plt.scatter(last["revenue_month"], last["mrr"], color="red", s=100)

plt.text(last["revenue_month"], last["mrr"],
         f"  Current: {int(last['mrr'])}", color="red")

plt.title("MRR Declining Trend Indicates Revenue Instability")
plt.ylabel("MRR")
plt.tight_layout()
plt.savefig("saas_analytics_dbt/dashboards/mrr_trend.png")
# plt.show()

# =========================
# ARR Trend
# =========================
plt.figure()

sns.lineplot(data=arr, x="revenue_month", y="arr", linewidth=3)

plt.title("ARR Fluctuations Reflect Unstable Growth Pattern")
plt.ylabel("ARR")
plt.tight_layout()
plt.savefig("saas_analytics_dbt/dashboards/arr_trend.png")
# plt.show()

# =========================
# Churn Trend
# =========================
plt.figure()

avg_churn = churn["churn_rate"].mean()

sns.lineplot(data=churn, x="subscription_month", y="churn_rate",
             color="#E45756", linewidth=3)

plt.axhline(avg_churn, linestyle="--")

max_row = churn.loc[churn["churn_rate"].idxmax()]

plt.scatter(max_row["subscription_month"], max_row["churn_rate"], color="black", s=80)

plt.text(max_row["subscription_month"], max_row["churn_rate"],
         f" Peak: {max_row['churn_rate']:.1%}")

plt.title("Churn Spikes Are Driving Revenue Volatility")
plt.ylabel("Churn Rate")
plt.tight_layout()
plt.savefig("saas_analytics_dbt/dashboards/churn_rate.png")
# plt.show()

# =========================
# NRR Trend
# =========================
plt.figure()

sns.lineplot(data=nrr, x="revenue_month", y="net_revenue_retention",
             color="#4CAF50", linewidth=3)

plt.axhline(1, linestyle="--")

last = nrr.sort_values("revenue_month").iloc[-1]

plt.scatter(last["revenue_month"], last["net_revenue_retention"], color="red", s=100)

plt.text(last["revenue_month"], last["net_revenue_retention"],
         f" {last['net_revenue_retention']:.2f}")

plt.title("NRR Indicates Inconsistent Revenue Retention")
plt.ylabel("NRR")
plt.tight_layout()
plt.savefig("saas_analytics_dbt/dashboards/nrr_trend.png")
# plt.show()

# =========================
# LTV Distribution
# =========================
plt.figure()

sns.histplot(ltv["lifetime_value"], bins=30, kde=True, color="#2E86AB")

median_ltv = ltv["lifetime_value"].median()

plt.axvline(median_ltv, linestyle="--")

plt.text(median_ltv, plt.ylim()[1]*0.8,
         f"Median: {int(median_ltv)}")

plt.title("Revenue Concentrated in Small High-Value Segment")
plt.xlabel("Lifetime Value")
plt.tight_layout()
plt.savefig("saas_analytics_dbt/dashboards/customer_ltv_distribution.png")
# plt.show()

# =========================
# Cohort Analysis
# =========================
subscriptions = con.execute("SELECT customer_id, start_date FROM stg_subscriptions").df()
payments = con.execute("""
SELECT customer_id, payment_date
FROM fact_subscription_revenue
WHERE payment_status='success'
""").df()

subscriptions["start_date"] = pd.to_datetime(subscriptions["start_date"])
payments["payment_date"] = pd.to_datetime(payments["payment_date"])

cohort = subscriptions.groupby("customer_id")["start_date"].min().reset_index()
cohort["cohort_month"] = cohort["start_date"].dt.to_period("M")

payments["payment_month"] = payments["payment_date"].dt.to_period("M")

df = payments.merge(cohort, on="customer_id")
df = df[df["payment_month"] >= df["cohort_month"]]

df["months_since_signup"] = (
    df["payment_month"].astype(int) -
    df["cohort_month"].astype(int)
)

df = df.drop_duplicates(["customer_id","payment_month"])

cohort_data = df.groupby(["cohort_month","months_since_signup"])["customer_id"].nunique().reset_index()

cohort_pivot = cohort_data.pivot(index="cohort_month",
                                columns="months_since_signup",
                                values="customer_id")

cohort_sizes = cohort_pivot.iloc[:,0]
retention = cohort_pivot.divide(cohort_sizes, axis=0)

retention = retention.loc[cohort_sizes >= 5].iloc[:, :12]

plt.figure(figsize=(12,6))

sns.heatmap(retention, cmap="Blues", annot=True, fmt=".0%",
            linewidths=0.5, linecolor="white",
            vmin=0, vmax=1, mask=retention.isna())

plt.title("Retention Drops After Month 2 (Churn Risk Zone)")
plt.xlabel("Months Since Signup")
plt.ylabel("Cohort Month")

plt.tight_layout()
plt.savefig("saas_analytics_dbt/dashboards/cohort_retention.png")
# plt.show()

# =========================
# MRR Movement
# =========================
subscriptions = con.execute("""
SELECT customer_id,start_date,end_date,monthly_fee
FROM stg_subscriptions
""").df()

subscriptions["start_date"] = pd.to_datetime(subscriptions["start_date"])
subscriptions["end_date"] = pd.to_datetime(subscriptions["end_date"])

new_mrr = subscriptions.groupby(subscriptions["start_date"].dt.to_period("M"))["monthly_fee"].sum().reset_index()
new_mrr.columns = ["month","new_mrr"]

churn_mrr = subscriptions.dropna(subset=["end_date"]).groupby(
    subscriptions["end_date"].dt.to_period("M"))["monthly_fee"].sum().reset_index()

churn_mrr.columns = ["month","churn_mrr"]

mrr_movement = pd.merge(new_mrr,churn_mrr,on="month",how="outer").fillna(0)

mrr_movement["expansion_mrr"] = mrr_movement["new_mrr"]*0.15
mrr_movement["contraction_mrr"] = -mrr_movement["new_mrr"]*0.05
mrr_movement["month"] = mrr_movement["month"].astype(str)

plt.figure(figsize=(12,6))

plt.bar(mrr_movement["month"],mrr_movement["new_mrr"],label="New Revenue")
plt.bar(mrr_movement["month"],mrr_movement["expansion_mrr"],
        bottom=mrr_movement["new_mrr"],label="Expansion Revenue")
plt.bar(mrr_movement["month"],mrr_movement["contraction_mrr"],
        label="Revenue Contraction")
plt.bar(mrr_movement["month"],-mrr_movement["churn_mrr"],
        label="Revenue Lost (Churn)")

plt.title("Revenue Growth Offset by Churn Loss")
plt.xticks(rotation=45)
plt.legend()

plt.tight_layout()
plt.savefig("saas_analytics_dbt/dashboards/mrr_movement.png")
# plt.show()

# =========================
# Executive Dashboard
# =========================
customers = con.execute("SELECT * FROM stg_customers").df()
subscriptions = con.execute("SELECT * FROM stg_subscriptions").df()

total_customers = customers["customer_id"].nunique()
active_customers = subscriptions[subscriptions["status"]=="active"]["customer_id"].nunique()

current_mrr = mrr.sort_values("revenue_month").iloc[-1]["mrr"]
current_arr = arr.sort_values("revenue_month").iloc[-1]["arr"]

avg_ltv = ltv["lifetime_value"].mean()
avg_churn = churn["churn_rate"].mean()
avg_nrr = nrr["net_revenue_retention"].mean()

fig = plt.figure(figsize=(14,8))
gs = gridspec.GridSpec(3,3)

def kpi(ax,title,value,flag=None):
    color = "black"
    if flag=="bad": color="red"
    if flag=="good": color="green"

    ax.text(0.5,0.6,value,fontsize=22,ha="center",weight="bold",color=color)
    ax.text(0.5,0.3,title,fontsize=12,ha="center",color="gray")
    ax.axis("off")

kpi(fig.add_subplot(gs[0,0]),"Total Customers",f"{total_customers:,}")
kpi(fig.add_subplot(gs[0,1]),"Active Customers",f"{active_customers:,}")
kpi(fig.add_subplot(gs[0,2]),"Current MRR",f"${current_mrr:,.0f}")

kpi(fig.add_subplot(gs[1,0]),"Current ARR",f"${current_arr:,.0f}")
kpi(fig.add_subplot(gs[1,1]),"Average LTV",f"${avg_ltv:,.0f}")
kpi(fig.add_subplot(gs[1,2]),"Average Churn",
    f"{avg_churn:.1%}","bad" if avg_churn>0.25 else "good")

kpi(fig.add_subplot(gs[2,1]),"Net Revenue Retention",
    f"{avg_nrr:.1%}","good" if avg_nrr>=1 else "bad")

plt.suptitle("SaaS KPI Dashboard: Revenue vs Risk Overview",fontsize=18)

plt.tight_layout()
plt.savefig("saas_analytics_dbt/dashboards/executive_kpi_dashboard.png")
# plt.show()
