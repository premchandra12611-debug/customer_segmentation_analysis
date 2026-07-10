import pandas as pd
import streamlit as st


@st.cache_data
def load_data():
    """
    Load the Online Retail dataset from an Excel file.

    Returns:
        pd.DataFrame: A DataFrame containing the loaded data.
    """
    df = pd.read_excel("Online Retail.xlsx")
    return df