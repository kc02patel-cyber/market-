
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

st.set_page_config(page_title="Lulu UAE Sales Dashboard", layout="wide")
st.title("Lulu Hypermarket UAE — Sales Dashboard (Synthetic Data, 100 rows)")

@st.cache_data
def generate_data(n=100, seed=42):
    np.random.seed(seed)
    customer_id = np.arange(1, n+1)
    age = np.random.randint(18, 70, n)
    gender = np.random.choice(["Male", "Female"], n, p=[0.55,0.45])
    location = np.random.choice(["Dubai","Abu Dhabi","Sharjah","Ajman","Fujairah","Ras Al Khaimah"], n)
    income_level = np.random.choice(["Low","Medium","High"], n, p=[0.35,0.45,0.20])
    product_category = np.random.choice(["Groceries","Electronics","Clothing","Home & Living","Pharmacy"], n)
    quantity = np.random.randint(1,6,n)
    price = np.round(np.random.uniform(10,1200,n),2)
    sales_amount = quantity * price
    purchase_date = pd.to_datetime("2025-01-01") + pd.to_timedelta(np.random.randint(0,90,n), unit="D")
    df = pd.DataFrame({
        "CustomerID": customer_id,
        "PurchaseDate": purchase_date,
        "Age": age,
        "Gender": gender,
        "Location": location,
        "IncomeLevel": income_level,
        "ProductCategory": product_category,
        "Quantity": quantity,
        "UnitPrice": price,
        "SalesAmount": sales_amount
    })
    return df

df = generate_data(100)

st.sidebar.header("Filters")
min_age, max_age = st.sidebar.slider("Age range", 18, 70, (18,70))
genders = st.sidebar.multiselect("Gender", options=df["Gender"].unique().tolist(), default=df["Gender"].unique().tolist())
locations = st.sidebar.multiselect("Location", options=sorted(df["Location"].unique().tolist()), default=sorted(df["Location"].unique().tolist()))
income = st.sidebar.multiselect("Income Level", options=["Low","Medium","High"], default=["Low","Medium","High"])
categories = st.sidebar.multiselect("Product Category", options=sorted(df["ProductCategory"].unique().tolist()), default=sorted(df["ProductCategory"].unique().tolist()))

filtered = df[
    (df["Age"] >= min_age) & (df["Age"] <= max_age) &
    (df["Gender"].isin(genders)) &
    (df["Location"].isin(locations)) &
    (df["IncomeLevel"].isin(income)) &
    (df["ProductCategory"].isin(categories))
]

st.markdown(f"**Rows after filters:** {filtered.shape[0]}")

c1, c2 = st.columns([2,1])

with c1:
    st.subheader("Sales by Product Category")
    fig_cat = px.bar(filtered.groupby("ProductCategory", as_index=False).agg({"SalesAmount":"sum"}).sort_values("SalesAmount", ascending=False),
                     x="ProductCategory", y="SalesAmount", labels={"SalesAmount":"Total Sales (AED)","ProductCategory":"Category"},
                     title="Total Sales by Category")
    st.plotly_chart(fig_cat, use_container_width=True)

    st.subheader("Sales by Location")
    fig_loc = px.bar(filtered.groupby("Location", as_index=False).agg({"SalesAmount":"sum"}).sort_values("SalesAmount", ascending=False),
                     x="Location", y="SalesAmount", title="Total Sales by Location")
    st.plotly_chart(fig_loc, use_container_width=True)

with c2:
    st.subheader("Key Metrics")
    total_sales = filtered["SalesAmount"].sum()
    avg_order = filtered["SalesAmount"].mean() if filtered.shape[0]>0 else 0
    num_orders = filtered.shape[0]
    st.metric("Total Sales (AED)", f"{total_sales:,.2f}")
    st.metric("Average Purchase Value (AED)", f"{avg_order:,.2f}")
    st.metric("Number of Transactions", f"{num_orders}")

    st.subheader("Top 5 Customers by Sales")
    top5 = filtered.groupby("CustomerID", as_index=False).agg({"SalesAmount":"sum"}).sort_values("SalesAmount", ascending=False).head(5)
    st.dataframe(top5)

st.subheader("Filtered Transactions (sample)")
st.dataframe(filtered.reset_index(drop=True).head(50))

st.markdown("""
---
**Notes**
- Data is synthetic (100 rows) and intended for demo / stakeholder exploration.
- Push this repository to GitHub and deploy on Streamlit Cloud.
""")
