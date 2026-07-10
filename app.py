import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from clean import clean_data
from load import load_data


st.title("🛒 Customer Segmentation Dashboard")

uploaded_file = st.file_uploader(
    "📂 Upload Excel File",
    type=["xlsx"]
)

if uploaded_file is not None:
    df = pd.read_excel(uploaded_file)
else:
    df = load_data()

df = clean_data(df)

st.subheader("Data After Cleaning")
st.write(df.head())

st.subheader("Dataset Shape")
st.write(df.shape)

st.subheader("Columns")
st.write(df.columns.tolist())

st.subheader("Data Types")
st.write(df.dtypes)

st.subheader("Missing Values")
st.write(df.isnull().sum())


st.subheader("RFM Table")

snapshot_date = df["InvoiceDate"].max() + pd.Timedelta(days=1)

rfm = df.groupby("CustomerID").agg({
    "InvoiceDate": lambda x: (snapshot_date - x.max()).days,
    "InvoiceNo": "nunique",
    "Revenue": "sum"
})
rfm.columns = ["Recency", "Frequency", "Monetary"]

# Add Country to RFM table
country_df = df.groupby("CustomerID")["Country"].first().reset_index()

rfm = rfm.reset_index()
rfm = rfm.merge(country_df, on="CustomerID", how="left")

total_customers = rfm.shape[0]
total_revenue = round(rfm["Monetary"].sum(), 2)
avg_revenue = round(rfm["Monetary"].mean(), 2)

col1, col2, col3 = st.columns(3)

col1.metric("👥 Total Customers", total_customers)
col2.metric("💰 Total Revenue", f"${total_revenue:,.2f}")
col3.metric("📈 Avg Revenue", f"${avg_revenue:,.2f}")

st.dataframe(rfm.head())


rfm["R_Score"] = pd.qcut(rfm["Recency"], 5, labels=[5, 4, 3, 2, 1]).astype(int)
rfm["F_Score"] = pd.qcut(
    rfm["Frequency"].rank(method="first"),
    5,
    labels=[1, 2, 3, 4, 5]
).astype(int)
rfm["M_Score"] = pd.qcut(
    rfm["Monetary"].rank(method="first"),
    5,
    labels=[1, 2, 3, 4, 5]
).astype(int)

rfm["RFM_Score"] = (
    rfm["R_Score"].astype(str) +
    rfm["F_Score"].astype(str) +
    rfm["M_Score"].astype(str)
)


def segment_customer(score):
    r, f, m = int(score[0]), int(score[1]), int(score[2])
    if score == "555":
        return "Champions"
    elif r >= 4 and f >= 4:
        return "Loyal Customers"
    elif r >= 3 and m >= 3:
        return "Potential Loyalists"
    else:
        return "Others"


rfm["Segment"] = rfm["RFM_Score"].apply(segment_customer)
st.subheader("Customer Segments")
st.dataframe(rfm.head())


st.sidebar.header("Filters")

selected_country = st.sidebar.selectbox(
    "Select Country",
    ["All"] + sorted(rfm["Country"].dropna().unique().tolist())
)

selected_segment = st.sidebar.selectbox(
    "Select Segment",
    ["All"] + sorted(rfm["Segment"].dropna().unique().tolist())
)

search_customer = st.sidebar.text_input(
    "Search Customer ID"
)


filtered_rfm = rfm.copy()

if selected_country != "All":
    filtered_rfm = filtered_rfm[filtered_rfm["Country"] == selected_country]

if selected_segment != "All":
    filtered_rfm = filtered_rfm[filtered_rfm["Segment"] == selected_segment]

if search_customer:
    filtered_rfm = filtered_rfm[
        filtered_rfm["CustomerID"].astype(str).str.contains(search_customer)
    ]


st.subheader("Segment Count")
segment_count = filtered_rfm["Segment"].value_counts()
st.write(segment_count)


st.subheader("Segment Distribution")
st.bar_chart(segment_count)


st.subheader("Segment Distribution (Pie Chart)")

if segment_count.empty:
    st.warning("No customer found.")
else:
    fig, ax = plt.subplots()

    ax.pie(
        segment_count,
        labels=segment_count.index,
        autopct="%1.1f%%",
        startangle=90
    )

    ax.axis("equal")
    st.pyplot(fig)


st.subheader("Revenue by Segment")

segment_revenue = filtered_rfm.groupby("Segment")["Monetary"].sum()
st.bar_chart(segment_revenue)


st.subheader("Top 10 Customers")

top_customers = filtered_rfm.sort_values(
    by="Monetary",
    ascending=False
).head(10)
st.dataframe(top_customers)


st.subheader("Top 10 Customers by Revenue")

fig, ax = plt.subplots(figsize=(10, 5))

ax.bar(
    top_customers.index.astype(str),
    top_customers["Monetary"]
)

ax.set_xlabel("Customer ID")
ax.set_ylabel("Revenue")
ax.set_title("Top 10 Customers by Revenue")

plt.xticks(rotation=45)

st.pyplot(fig)



st.subheader("📊 Business Insights")

if filtered_rfm.empty:
    st.warning("No data found for selected filters.")
else:
    st.success(f"""
• Total Customers : {filtered_rfm.shape[0]}

• Total Revenue : ${filtered_rfm['Monetary'].sum():,.2f}

• Average Revenue : ${filtered_rfm['Monetary'].mean():,.2f}

• Largest Segment :
{filtered_rfm['Segment'].value_counts().idxmax()}
""")


csv = filtered_rfm.to_csv(index=False).encode("utf-8")

st.download_button(
    label="📥 Download Filtered Data",
    data=csv,
    file_name="filtered_customers.csv",
    mime="text/csv"
)




























































































