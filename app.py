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

# Convert numeric columns correctly
for col in pdf.columns:
    pdf[col] = pd.to_numeric(pdf[col], errors="ignore")

# Vaex dataframe
df = vaex.from_pandas(pdf)

# Preview
st.subheader("🔍 Dataset Preview")
st.dataframe(pdf.head())

# Data types
st.subheader("📦 Data Types")
st.write(pdf.dtypes)

# Vaex statistics
st.subheader("📈 Basic Statistics (Vaex)")
st.write(df.describe())

# Histogram (true data, no fake bin logic)
numeric_cols = pdf.select_dtypes(include="number").columns.tolist()

if numeric_cols:
    column = st.selectbox("Select numeric column", numeric_cols)

    fig = px.histogram(
        pdf,
        x=column,
        nbins=20,
        title=f"Histogram of {column}"
    )

    st.plotly_chart(fig, use_container_width=True)

else:
    st.warning("No numeric columns available")

st.success("✅ Dashboard running successfully with Vaex + MongoDB!")
