import streamlit as st
import vaex
import pandas as pd
import matplotlib.pyplot as plt
from pymongo import MongoClient

# Cấu hình trang
st.set_page_config(page_title="Vaex MongoDB Analytics", layout="wide")

st.title("📊 Vaex + MongoDB Analytics Dashboard")

# 1. Kết nối và Lấy dữ liệu (Sử dụng Cache để tránh load lại liên tục)
@st.cache_data
def load_data():
    uri = "mongodb+srv://bigdata:bigdata123@bigdatacluster.ydpwbpy.mongodb.net/bigdata_midterm?retryWrites=true&w=majority"
    client = MongoClient(uri)
    db = client["bigdata_midterm"]
    collection = db["banking_call"]
    
    # Lấy toàn bộ dữ liệu
    data = list(collection.find({}, {"_id": 0}))
    if not data:
        return None
    
    # Chuyển sang Pandas trước khi đưa vào Vaex
    pdf = pd.DataFrame(data)
    
    # Ép kiểu dữ liệu (Quan trọng: Đảm bảo các cột số thực sự là số)
    for col in pdf.columns:
        if pdf[col].dtype == 'object':
            try:
                pdf[col] = pd.to_numeric(pdf[col])
            except:
                pass
    return vaex.from_pandas(pdf)

df = load_data()

if df is None:
    st.error("❌ Không tìm thấy dữ liệu trong MongoDB!")
    st.stop()

# 2. Dataset Preview
st.subheader("🔍 Dataset Preview")
st.dataframe(df.head(10).to_pandas_df()) # Chuyển về pandas để Streamlit hiển thị đẹp hơn

# 3. Thống kê cơ bản
st.subheader("📈 Basic Statistics")
# Vaex .describe() trả về dataframe, cần .to_pandas_df() để hiển thị
st.write(df.describe().to_pandas_df())

---

# 4. Trực quan hóa dữ liệu (Fix lỗi trống cột/biểu đồ)
st.subheader("📊 Phân tích Biểu đồ")

# Lấy danh sách cột là kiểu số
numeric_cols = [name for name, dtype in df.dtypes.items() if dtype.is_numpy or dtype.is_float or dtype.is_integer]

if numeric_cols:
    column = st.selectbox("Chọn cột dữ liệu để vẽ Histogram:", numeric_cols)
    
    # Tính toán Histogram bằng Vaex (hiệu suất cao)
    # Chúng ta lấy min, max để chia bin
    xmin, xmax = df.minmax(column)
    
    # Vẽ biểu đồ
    fig, ax = plt.subplots(figsize=(10, 4))
    df.viz.histogram(column, show=False, ax=ax) # Sử dụng thư viện viz tích hợp của Vaex
    
    ax.set_title(f"Phân phối của cột: {column}")
    ax.set_xlabel(column)
    ax.set_ylabel("Tần suất")
    
    st.pyplot(fig) # Hiển thị biểu đồ lên Streamlit
    
    # Hiển thị thêm bảng đếm số lượng bản ghi
    st.info(f"Tổng số bản ghi: {len(df):,}")
else:
    st.warning("⚠️ Không tìm thấy cột dữ liệu dạng số nào để vẽ biểu đồ.")

st.success("✅ Dashboard đã tải thành công!")