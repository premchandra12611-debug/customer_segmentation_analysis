import streamlit as st


@st.cache_data
def clean_data(df):
    st.subheader("Data Cleaning")
    st.write("Original Shape:", df.shape)

    df = df.dropna(subset=["CustomerID"])
    df = df[df["Quantity"] > 0]
    df = df[df["UnitPrice"] > 0].copy()

    df["Revenue"] = df["Quantity"] * df["UnitPrice"]

    st.write("Cleaning shape:", df.shape)

    return df