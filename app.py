import streamlit as st
import vaex
from pymongo import MongoClient
import pandas as pd

st.set_page_config(page_title="Vaex MongoDB Analytics", layout="wide")

st.title("📊 Vaex + MongoDB Analytics Dashboard")

# MongoDB connection
uri = "mongodb+srv://bigdata:bigdata123@bigdatacluster.ydpwbpy.mongodb.net/bigdata_midterm?retryWrites=true&w=majority"
client = MongoClient(uri)

db = client["bigdata_midterm"]
collection = db["banking_call"]

# Load data from MongoDB
data = list(collection.find({}, {"_id": 0}))

if len(data) == 0:
    st.error("No data found in MongoDB collection")
    st.stop()

pdf = pd.DataFrame(data)

# Convert to Vaex dataframe
df = vaex.from_pandas(pdf)

st.subheader("🔍 Dataset Preview")
st.dataframe(pdf.head())

st.subheader("📈 Basic Statistics (Vaex)")
st.write(df.describe())

# Column selection
numeric_cols = pdf.select_dtypes(include="number").columns.tolist()

if numeric_cols:
    column = st.selectbox("Select numeric column for histogram", numeric_cols)
    hist = df[column].histogram()
    st.subheader(f"Histogram: {column}")
    st.write(hist)
else:
    st.warning("No numeric columns available for histogram")

st.success("✅ Vaex is running successfully online!")
