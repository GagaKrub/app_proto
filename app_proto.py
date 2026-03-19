import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Electricity Anomaly Detection", layout="wide")

st.title("⚡ Smart Grid Anomaly Detection System")
st.markdown("Prototype สำหรับตรวจจับการใช้ไฟฟ้าผิดปกติ (Crypto Mining)")

# -----------------------------
# 📊 Generate Data
# -----------------------------
def generate_data(mode):
    hours = np.arange(24)

    if mode == "🏠 บ้านปกติ":
        data = 2 + np.sin(hours/24 * 2*np.pi) * 2 + np.random.normal(0, 0.3, 24)

    elif mode == "🏢 ธุรกิจ":
        data = 2 + np.sin((hours-6)/24 * 2*np.pi) * 2 + np.random.normal(0, 0.3, 24)

    elif mode == "⚠️ ขุดคริปโต":
        data = np.ones(24) * 5 + np.random.normal(0, 0.1, 24)

    return np.clip(data, 0, None)

# -----------------------------
# 🤖 Feature Extraction
# -----------------------------
def extract_features(data):
    mean = np.mean(data)
    std = np.std(data)
    peak = np.max(data) - np.min(data)
    night = np.mean(data[0:6])
    day = np.mean(data[12:18])
    ratio = night / (day + 1e-5)

    return mean, std, peak, ratio

# -----------------------------
# 🧠 Detection Logic
# -----------------------------
def detect(mean, std, peak, ratio):
    if std < 0.5 and peak < 1.5 and ratio > 0.9:
        return "⚠️ Suspected Crypto Mining", 0.9
    elif std < 1:
        return "🤔 Slightly Abnormal", 0.6
    else:
        return "✅ Normal", 0.95

# -----------------------------
# 🎛️ Sidebar Control
# -----------------------------
st.sidebar.header("⚙️ Control Panel")

mode = st.sidebar.selectbox(
    "เลือกประเภทข้อมูล",
    ["🏠 บ้านปกติ", "🏢 ธุรกิจ", "⚠️ ขุดคริปโต"]
)

miners = st.sidebar.slider("จำนวนเครื่องขุด (Simulation)", 0, 10, 0)

uploaded_file = st.sidebar.file_uploader("📂 Upload CSV", type=["csv"])

# -----------------------------
# 📊 Data Source
# -----------------------------
if uploaded_file:
    df = pd.read_csv(uploaded_file)
    data = df.iloc[:, 0].values[:24]
    source = "📂 Uploaded Data"

else:
    base = generate_data(mode)
    data = base + miners * 0.5
    source = "🧪 Simulated Data"

# -----------------------------
# 📈 Plot
# -----------------------------
st.subheader(f"📊 Load Profile ({source})")

fig, ax = plt.subplots()
ax.plot(data, marker='o')
ax.set_xlabel("Hour")
ax.set_ylabel("Load (kW)")
ax.set_title("24-Hour Electricity Consumption")
st.pyplot(fig)

# -----------------------------
# 🔍 Analysis
# -----------------------------
mean, std, peak, ratio = extract_features(data)
label, confidence = detect(mean, std, peak, ratio)

col1, col2 = st.columns(2)

with col1:
    st.subheader("🔍 Detection Result")
    st.write(f"**Result:** {label}")
    st.write(f"**Confidence:** {confidence*100:.1f}%")

with col2:
    st.subheader("📊 Key Features")
    st.write(f"Mean Load: {mean:.2f}")
    st.write(f"Std Dev: {std:.2f}")
    st.write(f"Peak Difference: {peak:.2f}")
    st.write(f"Night/Day Ratio: {ratio:.2f}")

# -----------------------------
# 💡 Explanation
# -----------------------------
st.subheader("💡 Explanation")

if "Crypto" in label:
    st.error("""
    ⚠️ พฤติกรรมเข้าข่ายการขุดคริปโต:
    - ใช้ไฟคงที่ตลอด 24 ชม.
    - ความแปรปรวนต่ำ
    - ไม่มีช่วง peak usage
    """)

elif "Abnormal" in label:
    st.warning("""
    🤔 พบความผิดปกติบางส่วน:
    - pattern เริ่มไม่เหมือนผู้ใช้ทั่วไป
    - ควรตรวจสอบเพิ่มเติม
    """)

else:
    st.success("""
    ✅ การใช้ไฟปกติ:
    - มี pattern กลางวัน/กลางคืน
    - มี peak usage ชัดเจน
    """)

# -----------------------------
# 🚨 Alert
# -----------------------------
if "Crypto" in label:
    st.subheader("🚨 Alert System")
    st.error("⚠️ High Risk: ตรวจพบความเสี่ยงสูงในการลักลอบขุดคริปโต")

# -----------------------------
# 📌 Footer
# -----------------------------
st.markdown("---")
st.markdown("Prototype by Smart Grid Detection System")

st.subheader("🔌 Transformer Monitoring (Power Theft Detection)")

st.sidebar.header("⚡ Transformer Settings")

transformer_input = st.sidebar.slider(
    "โหลดรวมจากหม้อแปลง (kW)",
    0, 200, 80
)

loss_threshold = st.sidebar.slider(
    "Loss Threshold (%)",
    0, 50, 15
)

# 🔥 เลือกโหมด measured load
measured_mode = st.sidebar.radio(
    "Measured Load Source",
    ["ใช้ค่าจากระบบ (Auto)", "กำหนดเอง (Manual)"]
)

# -----------------------------
# 📊 Measured Load
# -----------------------------
if measured_mode == "ใช้ค่าจากระบบ (Auto)":
    measured_load = np.mean(data)

else:
    measured_load = st.sidebar.slider(
        "Measured Load (kW)",
        0, 200, int(np.mean(data))
    )

# -----------------------------
# 📊 คำนวณ
# -----------------------------
loss = transformer_input - measured_load
loss_percent = (loss / transformer_input) * 100 if transformer_input > 0 else 0

# -----------------------------
# 📋 แสดงผล
# -----------------------------
st.write(f"⚡ Transformer Input: {transformer_input:.2f} kW")
st.write(f"🏠 Measured Load: {measured_load:.2f} kW")
st.write(f"🔍 Loss: {loss:.2f} kW ({loss_percent:.2f}%)")

# -----------------------------
# 🚨 Alert
# -----------------------------
if loss_percent > loss_threshold:
    st.error("🚨 High Risk: ตรวจพบการลักลอบใช้ไฟ (Bypass)")
elif loss_percent > loss_threshold * 0.7:
    st.warning("⚠️ Moderate Risk")
else:
    st.success("✅ ปกติ")

# -----------------------------
# 📊 Visualization
# -----------------------------
fig2, ax2 = plt.subplots()
ax2.bar(["Transformer Input", "Measured"], [transformer_input, measured_load])
ax2.set_ylabel("kW")

st.pyplot(fig2)