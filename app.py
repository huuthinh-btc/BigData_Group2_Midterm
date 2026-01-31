import streamlit as st
import vaex
from pymongo import MongoClient
import pandas as pd
import plotly.express as px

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

# Pandas dataframe
pdf = pd.DataFrame(data)

# Force numeric conversion where possible
pdf = pdf.apply(pd.to_numeric, errors="ignore")

# Convert to Vaex
df = vaex.from_pandas(pdf)

# Preview
st.subheader("🔍 Dataset Preview")
st.dataframe(pdf.head())

# Data types (debug)
st.subheader("📦 Data Types")
st.write(pdf.dtypes)

# Vaex stats
st.subheader("📈 Basic Statistics (Vaex)")
st.write(df.describe())

# Histogram
numeric_cols = pdf.select_dtypes(include="number").columns.tolist()

if numeric_cols:
    column = st.selectbox("Select numeric column", numeric_cols)

    values = pdf[column].dropna()

    fig = px.histogram(
        values,
        nbins=20,
        title=f"Histogram of {column}"
    )

    st.plotly_chart(fig, use_container_width=True)

else:
    st.warning("No numeric columns available")

st.success("✅ Dashboard running successfully with Vaex + MongoDB!")
