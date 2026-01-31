import streamlit as st
import vaex
import pandas as pd
import matplotlib.pyplot as plt
from pymongo import MongoClient

# 1. Cấu hình trang
st.set_page_config(page_title="Vaex MongoDB Analytics", layout="wide")

st.title("📊 Vaex + MongoDB Analytics Dashboard")

# 2. Kết nối và Lấy dữ liệu
@st.cache_data
def load_data():
    uri = "mongodb+srv://bigdata:bigdata123@bigdatacluster.ydpwbpy.mongodb.net/bigdata_midterm?retryWrites=true&w=majority"
    try:
        client = MongoClient(uri)
        db = client["bigdata_midterm"]
        collection = db["banking_call"]
        
        data = list(collection.find({}, {"_id": 0}))
        if not data:
            return None
        
        pdf = pd.DataFrame(data)
        
        # Ép kiểu dữ liệu số để tránh lỗi khi vẽ biểu đồ
        for col in pdf.columns:
            if pdf[col].dtype == 'object':
                try:
                    pdf[col] = pd.to_numeric(pdf[col])
                except:
                    pass
        
        # Chuyển sang Vaex
        return vaex.from_pandas(pdf)
    except Exception as e:
        st.error(f"Lỗi kết nối: {e}")
        return None

df = load_data()

if df is None:
    st.error("❌ Không thể tải dữ liệu!")
    st.stop()

# Hàm hỗ trợ hiển thị an toàn cho cả Vaex và Pandas
def safe_display(obj):
    if hasattr(obj, 'to_pandas'):
        return obj.to_pandas()
    return obj

# 3. Hiển thị dữ liệu
st.subheader("🔍 Dataset Preview")
# Lấy 10 dòng đầu và hiển thị
st.dataframe(safe_display(df.head(10)))

st.subheader("📈 Thống kê mô tả (Descriptive Statistics)")
# Fix lỗi AttributeError ở đây bằng cách dùng safe_display
summary = df.describe()
st.write(safe_display(summary))

st.divider()

# 4. Trực quan hóa dữ liệu
st.subheader("📊 Phân tích Biểu đồ")

# Lọc các cột là số
numeric_cols = [name for name, dtype in df.dtypes.items() if dtype.is_numpy or dtype.is_float or dtype.is_integer]

if numeric_cols:
    column = st.selectbox("Chọn cột dữ liệu để vẽ Histogram:", numeric_cols)
    
    fig, ax = plt.subplots(figsize=(10, 5))
    
    # Sử dụng viz của vaex để vẽ
    df.viz.histogram(column, show=False, ax=ax)
    
    ax.set_title(f"Phân phối của: {column}")
    st.pyplot(fig)
else:
    st.warning("⚠️ Không tìm thấy cột dữ liệu số.")

st.success("✅ Dashboard đã được sửa lỗi thành công!")