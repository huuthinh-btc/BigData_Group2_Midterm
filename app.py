import streamlit as st
import vaex
from pymongo import MongoClient
import pandas as pd
import plotly.express as px
import numpy as np

st.set_page_config(page_title="Vaex MongoDB Analytics", layout="wide")

st.title("📊 Vaex + MongoDB Analytics Dashboard")

# MongoDB connection
uri = "mongodb+srv://bigdata:bigdata123@bigdatacluster.ydpwbpy.mongodb.net/bigdata_midterm?retryWrites=true&w=majority"
client = MongoClient(uri)

db = client["bigdata_midterm"]
collection = db["banking_call"]

# Load data
data = list(collection.find({}, {"_id": 0}))

if len(data) == 0:
    st.error("No data found in MongoDB collection")
    st.stop()

pdf = pd.DataFrame(data)
df = vaex.from_pandas(pdf)

# Preview
st.subheader("🔍 Dataset Preview")
st.dataframe(pdf.head())

# Statistics
st.subheader("📈 Basic Statistics (Vaex)")
st.write(df.describe())

# Histogram
numeric_cols = pdf.select_dtypes(include="number").columns.tolist()

if numeric_cols:
    column = st.selectbox("Select numeric column", numeric_cols)

    # Vaex histogram
    counts = df.count(binby=column, limits="minmax", shape=20)

    # Real bin values
    min_val = pdf[column].min()
    max_val = pdf[column].max()
    bins = np.linspace(min_val, max_val, len(counts))

    fig = px.bar(
        x=bins,
        y=counts,
        labels={"x": column, "y": "Count"},
        title=f"Histogram of {column}"
    )

    st.plotly_chart(fig, use_container_width=True)

else:
    st.warning("No numeric columns available")

st.success("✅ Vaex is running successfully online!")
