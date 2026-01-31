import streamlit as st
import vaex
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from pymongo import MongoClient

# 1. Cấu hình trang
st.set_page_config(page_title="Vaex MongoDB Analytics", layout="wide")

st.title("📊 Vaex + MongoDB Analytics Dashboard")

# --- HÀM TRỢ GIÚP VẠN NĂNG ---
def force_to_pandas(obj):
    """Chuyển đổi bất kỳ đối tượng Vaex nào sang Pandas một cách an toàn"""
    if isinstance(obj, pd.DataFrame):
        return obj
    # Thử các phương thức phổ biến của Vaex
    for method in ['to_pandas_df', 'to_pandas', 'to_dict']:
        if hasattr(obj, method):
            try:
                result = getattr(obj, method)()
                return pd.DataFrame(result) if method == 'to_dict' else result
            except:
                continue
    # Nếu là Vaex dataframe nhưng không có phương thức trên, lấy giá trị thô
    try:
        return pd.DataFrame({name: obj[name].values for name in obj.column_names})
    except:
        return obj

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
    st.subheader("🔍 Dataset Preview")
    # Sử dụng hàm force_to_pandas để an toàn tuyệt đối
    preview_data = force_to_pandas(df.head(10))
    st.dataframe(preview_data)

with col2:
    st.subheader("📈 Statistics")
    # Vaex describe thường trả về Pandas, dùng hàm an toàn để bọc lại
    stats = df.describe()
    st.write(force_to_pandas(stats))

st.divider()

# 4. Vẽ biểu đồ Histogram
st.subheader("📊 Phân tích Biểu đồ Histogram")

# Lấy danh sách cột số bằng cách kiểm tra kiểu dữ liệu của Vaex
numeric_cols = [name for name in df.column_names if df[name].dtype.is_float or df[name].dtype.is_integer]

if numeric_cols:
    column = st.selectbox("Chọn cột dữ liệu để vẽ:", numeric_cols)
    
    # Tính toán Histogram bằng Vaex (Cực nhanh)
    # limits='minmax' để tự động xác định phạm vi
    try:
        counts = df.count(binby=column, shape=30, limits='minmax')
        min_val, max_val = df.minmax(column)
        
        # Tạo trục X cho biểu đồ
        x_values = np.linspace(min_val, max_val, 30)

        fig, ax = plt.subplots(figsize=(10, 4))
        ax.bar(x_values, counts, width=(max_val - min_val)/30, color='#1f77b4', edgecolor='white')
        
        ax.set_title(f"Phân phối của: {column}", fontsize=14)
        ax.set_xlabel(column)
        ax.set_ylabel("Tần suất (Count)")
        ax.grid(axis='y', linestyle='--', alpha=0.7)
        
        st.pyplot(fig)
    except Exception as e:
        st.error(f"Không thể vẽ biểu đồ cho cột này: {e}")
else:
    st.warning("⚠️ Không tìm thấy cột dữ liệu số.")

st.success("✅ Dashboard đã khắc phục lỗi DataFrameLocal!")