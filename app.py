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

# ========== FIX: Convert numeric columns correctly ==========
for col in pdf.columns:
    pdf[col] = pd.to_numeric(pdf[col], errors="coerce")  # Changed to "coerce"

# ========== ADD: Check for missing data ==========
st.subheader("🔍 Data Quality Check")
st.write("Missing values per column:")
st.write(pdf.isnull().sum())
st.write(f"Total rows: {len(pdf)}")

# Vaex dataframe
df = vaex.from_pandas(pdf)

# Preview
st.subheader("🔍 Dataset Preview")
st.dataframe(pdf.head(20))  # Show more rows

# Data types
st.subheader("📦 Data Types")
st.write(pdf.dtypes)

# Vaex statistics
st.subheader("📈 Basic Statistics (Vaex)")
st.write(df.describe())

# ========== FIX: Filter out columns with all NaN ==========
numeric_cols = pdf.select_dtypes(include="number").columns.tolist()
numeric_cols = [col for col in numeric_cols if pdf[col].notna().sum() > 0]  # Only columns with data

if numeric_cols:
    column = st.selectbox("Select numeric column", numeric_cols)
    
    # ========== ADD: Show value distribution ==========
    st.write(f"Value range for {column}:")
    st.write(f"Min: {pdf[column].min()}, Max: {pdf[column].max()}")
    st.write(f"Non-null count: {pdf[column].notna().sum()}")
    
    # ========== FIX: Remove NaN values before plotting ==========
    plot_data = pdf[pdf[column].notna()]
    
    if len(plot_data) > 0:
        fig = px.histogram(
            plot_data,
            x=column,
            nbins=30,  # Increased bins
            title=f"Histogram of {column}",
            labels={column: column.capitalize()},
            color_discrete_sequence=['#636EFA']
        )
        fig.update_layout(
            xaxis_title=column.capitalize(),
            yaxis_title="Count",
            showlegend=False
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning(f"No valid data for column '{column}'")
else:
    st.warning("No numeric columns with valid data available")

st.success("✅ Dashboard running successfully with Vaex + MongoDB!")
![image](https://cdn-uploads.huggingface.co/production/uploads/697daf71fa9b3b55cf165598/KE4k3v6ZfWnVWNV4BxzAg.png)
