import streamlit as st
import numpy as np
import plotly.graph_objects as go

# --- 1. 全局配置 ---
st.set_page_config(page_title="Universal Horn Designer", layout="wide")
st.title("📡 Universal Horn Antenna Design Tool")
st.markdown("Select flare direction and adjust parameters to see how geometry affects the beam.")

# --- 2. 侧边栏：核心变量控制 ---
st.sidebar.header("Step 1: Waveguide & Frequency")
freq = st.sidebar.number_input("Frequency (GHz)", 1.0, 40.0, 10.0)
lam = 300 / freq
a = st.sidebar.number_input("Waveguide Width a (mm)", value=22.86)  # WR-90
b = st.sidebar.number_input("Waveguide Height b (mm)", value=10.16)

st.sidebar.header("Step 2: Flare Configuration")
# 响应题目中的 flare direction
flare_type = st.sidebar.selectbox("Flare Direction",
                                  ["H-Plane (Horizontal)", "E-Plane (Vertical)", "Pyramidal (Both)"])

L = st.sidebar.slider("Axial Length L (mm)", 30.0, 500.0, 150.0)

# 响应题目中的 flare angle (通过 A, B 间接体现，或直接显示结果)
st.sidebar.subheader("Aperture Control")
if flare_type == "H-Plane (Horizontal)":
    A = st.sidebar.slider("Aperture Width A (mm)", a, 400.0, 120.0)
    B = b
elif flare_type == "E-Plane (Vertical)":
    A = a
    B = st.sidebar.slider("Aperture Height B (mm)", b, 400.0, 100.0)
else:
    A = st.sidebar.slider("Aperture Width A (mm)", a, 400.0, 135.4)
    B = st.sidebar.slider("Aperture Height B (mm)", b, 400.0, 105.8)

# --- 3. 几何与角度计算 ---
# 响应题目中的 flare angle
angle_h = np.degrees(np.arctan((A - a) / (2 * L))) * 2  # 总张角
angle_e = np.degrees(np.arctan((B - b) / (2 * L))) * 2

# 计算斜边半径
rho_h = L / np.cos(np.radians(angle_h / 2))
rho_e = L / np.cos(np.radians(angle_e / 2))

# 相位误差
t = (A ** 2) / (8 * lam * rho_h) if A > a else 0
s = (B ** 2) / (8 * lam * rho_e) if B > b else 0


# --- 4. 性能计算 (2D Radiation Pattern) ---
def compute_pattern(dim, phase_err, theta):
    u = (np.pi * dim / lam) * np.sin(theta)
    # 模拟相位误差对主瓣相干性的破坏
    loss_factor = np.exp(-2 * phase_err)
    field = np.abs(np.sinc(u / np.pi)) * loss_factor
    return 20 * np.log10(field + 1e-6)


theta = np.linspace(-np.pi / 2, np.pi / 2, 1000)
db_h = np.maximum(compute_pattern(A, t, theta), -40)
db_e = np.maximum(compute_pattern(B, s, theta), -40)

# --- 5. 结果展示 ---
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("📐 Geometry Feedback")
    st.write(f"**Flare Direction:** {flare_type}")
    st.write(f"**H-Plane Flare Angle:** {angle_h:.2f}°")
    st.write(f"**E-Plane Flare Angle:** {angle_e:.2f}°")
    st.write(f"**Phase Error (H/E):** {t:.3f}λ / {s:.3f}λ")

    # 简单的文本可视化图形提示
    if flare_type == "Pyramidal (Both)":
        st.caption("Mode: Dual-flare (High Directivity)")
    else:
        st.caption("Mode: Single-flare (Fan-beam)")

with col2:
    st.subheader("📡 2D Radiation Pattern (Polar View)")
    fig = go.Figure()

    # 极坐标绘图：H面
    fig.add_trace(go.Scatterpolar(
        r=db_h + 40,  # 平移数据，因为极坐标半径不能为负，我们将-40dB设为原点(0)
        theta=np.degrees(theta),
        mode='lines',
        name="H-Plane",
        line_color='red'
    ))

    # 极坐标绘图：E面
    fig.add_trace(go.Scatterpolar(
        r=db_e + 40,
        theta=np.degrees(theta),
        mode='lines',
        name="E-Plane",
        line_color='blue'
    ))

    fig.update_layout(
        polar=dict(
            angularaxis=dict(
                rotation=90,  # 0度朝上
                direction="clockwise"
            ),
            radialaxis=dict(
                range=[0, 40],  # 对应 -40dB 到 0dB
                tickvals=[0, 10, 20, 30, 40],
                ticktext=['-40dB', '-30dB', '-20dB', '-10dB', '0dB']  # 还原dB刻度文字
            )
        ),
        height=500,
        showlegend=True
    )
    st.plotly_chart(fig, use_container_width=True)