"""
5G 信号可视化看板 — Streamlit 入口。
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd
import pydeck as pdk
import streamlit as st

from signal_utils import (
    attach_rsrp_colors,
    band_cell_counts,
    filter_by_sidebar,
    load_signal_csv,
    terminal_type_shares,
)

st.set_page_config(page_title="5G 信号可视化看板", layout="wide")

st.title("📡 5G 信号可视化看板")
st.caption("Code with AI · 路测数据交互可视化")

# --- 数据加载 ---
try:
    raw_df = load_signal_csv()
except FileNotFoundError:
    st.error("未找到数据文件，请将 `data/signal_samples.csv` 置于项目目录下。")
    st.stop()

# --- 侧边栏筛选（进阶：联动地图与图表） ---
st.sidebar.header("筛选条件")
all_bands = sorted(raw_df["Band"].astype(str).unique())
rsrp_lo_data = float(raw_df["RSRP_dBm"].min())
rsrp_hi_data = float(raw_df["RSRP_dBm"].max())

selected_bands = st.sidebar.multiselect(
    "频段 Band",
    options=all_bands,
    default=all_bands,
    help="可多选；清空则不显示任何采样点。",
)
rsrp_range = st.sidebar.slider(
    "RSRP 范围 (dBm)",
    min_value=rsrp_lo_data,
    max_value=rsrp_hi_data,
    value=(rsrp_lo_data, rsrp_hi_data),
    step=0.5,
)

filtered = filter_by_sidebar(
    raw_df,
    bands=selected_bands,
    rsrp_min=rsrp_range[0],
    rsrp_max=rsrp_range[1],
)
colored = attach_rsrp_colors(filtered)

st.sidebar.metric("当前采样点数", len(filtered))

# --- 图例说明 ---
legend_cols = st.columns(4)
legend_cols[0].markdown("🟢 **优** RSRP > -90 dBm")
legend_cols[1].markdown("🟡 **中** -110 ~ -90 dBm")
legend_cols[2].markdown("🔴 **弱** RSRP < -110 dBm")
legend_cols[3].markdown("📊 柱高 ∝ 下载速率 (Mbps)")

tab_2d, tab_3d = st.tabs(["2D 信号散点地图", "3D 极客柱状图"])

# 共用视图状态
if len(filtered) > 0:
    view_lat = float(filtered["Latitude"].mean())
    view_lon = float(filtered["Longitude"].mean())
    zoom = 10.5
else:
    view_lat, view_lon = 31.23, 121.47
    zoom = 10.0

view_state = pdk.ViewState(
    latitude=view_lat,
    longitude=view_lon,
    zoom=zoom,
    pitch=0,
    bearing=0,
)

if len(filtered) == 0:
    st.warning("当前筛选条件下无数据，请调整侧边栏。")

# --- Tab 1: 2D ScatterplotLayer，颜色随 RSRP ---
with tab_2d:
    if len(colored) > 0:
        scatter_layer = pdk.Layer(
            "ScatterplotLayer",
            data=colored,
            id="rsrp-scatter",
            get_position="[Longitude, Latitude]",
            get_fill_color="[r, g, b, a]",
            get_radius=120,
            radius_scale=1,
            radius_min_pixels=4,
            radius_max_pixels=28,
            pickable=True,
        )
        tooltip = {
            "html": "<b>RSRP</b> {RSRP_dBm} dBm<br/><b>Band</b> {Band}<br/><b>SINR</b> {SINR_dB} dB",
            "style": {"backgroundColor": "#1e1e1e", "color": "white"},
        }
        deck_2d = pdk.Deck(
            layers=[scatter_layer],
            initial_view_state=view_state,
            map_style=pdk.map_styles.CARTO_ROAD,
            tooltip=tooltip,
        )
        st.pydeck_chart(deck_2d, use_container_width=True)
    else:
        st.info("无数据可绘制。")

# --- Tab 2: 3D ColumnLayer，高度随 Download_Mbps ---
with tab_3d:
    view_3d = pdk.ViewState(
        latitude=view_lat,
        longitude=view_lon,
        zoom=zoom,
        pitch=50,
        bearing=-15,
    )
    if len(filtered) > 0:
        col_df = filtered.copy()
        # 柱体填充色仍按 RSRP 规则，与 2D 一致
        col_df = attach_rsrp_colors(col_df)
        column_layer = pdk.Layer(
            "ColumnLayer",
            data=col_df,
            id="dl-columns",
            get_position="[Longitude, Latitude]",
            get_elevation="Download_Mbps",
            elevation_scale=4,
            radius=90,
            get_fill_color="[r, g, b, a]",
            pickable=True,
            auto_highlight=True,
        )
        tooltip_3d = {
            "html": "<b>下载</b> {Download_Mbps} Mbps<br/><b>RSRP</b> {RSRP_dBm} dBm<br/><b>终端</b> {TerminalType}",
            "style": {"backgroundColor": "#1e1e1e", "color": "white"},
        }
        deck_3d = pdk.Deck(
            layers=[column_layer],
            initial_view_state=view_3d,
            map_style=pdk.map_styles.CARTO_ROAD,
            tooltip=tooltip_3d,
        )
        st.pydeck_chart(deck_3d, use_container_width=True)
    else:
        st.info("无数据可绘制。")

st.subheader("数据概览")
chart_left, chart_right = st.columns(2)

with chart_left:
    st.markdown("**各频段采样点数**")
    if len(filtered) > 0:
        bc = band_cell_counts(filtered)
        st.bar_chart(pd.DataFrame({"samples": bc}))
    else:
        st.caption("暂无数据")

with chart_right:
    st.markdown("**终端类型占比**")
    if len(filtered) > 0:
        tt = terminal_type_shares(filtered)
        # 小尺寸 + 不随列宽拉伸，避免在 wide 布局下饼图过大
        fig, ax = plt.subplots(figsize=(2.8, 2.8), dpi=100)
        ax.pie(
            tt.values,
            labels=tt.index,
            autopct="%1.1f%%",
            startangle=90,
            textprops={"fontsize": 9},
        )
        ax.axis("equal")
        fig.tight_layout()
        st.pyplot(fig, clear_figure=True, use_container_width=False)
        plt.close(fig)
    else:
        st.caption("暂无数据")

with st.expander("原始数据预览（当前筛选）"):
    if len(filtered) > 0:
        st.dataframe(
            filtered,
            use_container_width=True,
            height=240,
        )
    else:
        st.caption("无行可显示")
