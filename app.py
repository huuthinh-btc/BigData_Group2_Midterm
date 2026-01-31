import streamlit as st
import vaex
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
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
        
        # Ép kiểu dữ liệu số
        for col in pdf.columns:
            if pdf[col].dtype == 'object':
                try:
                    pdf[col] = pd.to_numeric(pdf[col])
                except:
                    pass
        
        return vaex.from_pandas(pdf)
    except Exception as e:
        st.error(f"Lỗi kết nối MongoDB: {e}")
        return None

df = load_data()

if df is None:
    st.error("❌ Không thể tải dữ liệu!")
    st.stop()

# 3. Hiển thị dữ liệu mẫu và Thống kê
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("🔍 Data Preview")
    st.dataframe(df.head(10).to_pandas())

with col2:
    st.subheader("📈 Statistics")
    # Vaex describe trả về pandas-like dataframe
    st.write(df.describe())

st.divider()

# 4. Vẽ biểu đồ Histogram (Cách thủ công an toàn)
st.subheader("📊 Phân tích Biểu đồ Histogram")

numeric_cols = [name for name, dtype in df.dtypes.items() if dtype.is_numpy or dtype.is_float or dtype.is_integer]

if numeric_cols:
    column = st.selectbox("Chọn cột dữ liệu:", numeric_cols)
    
    # Sử dụng Vaex để tính toán Histogram (Xử lý cực nhanh trên Big Data)
    # Chúng ta chia làm 30 bins
    counts = df.count(binby=column, shape=30, limits='minmax')
    limits = df.minmax(column)
    x_values = np.linspace(limits[0], limits[1], 30)

    # Vẽ biểu đồ bằng Matplotlib chuẩn
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.bar(x_values, counts, width=(limits[1]-limits[0])/30, color='skyblue', edgecolor='black', alpha=0.7)
    
    ax.set_title(f"Phân phối của cột: {column}")
    ax.set_xlabel(column)
    ax.set_ylabel("Số lượng bản ghi")
    
    st.pyplot(fig)
    
    # Bonus: Hiển thị biểu đồ dạng bảng của Streamlit (tùy chọn)
    if st.checkbox("Hiển thị dạng bảng số liệu"):
        chart_data = pd.DataFrame({'Giá trị': x_values, 'Số lượng': counts})
        st.line_chart(chart_data.set_index('Giá trị'))

else:
    st.warning("⚠️ Không tìm thấy cột dữ liệu số.")

st.success("✅ Dashboard đã được sửa lỗi hiển thị!")