"""
5G 路测数据处理工具：加载 CSV、RSRP 着色规则、侧边栏筛选。
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

# 相对项目根目录的默认数据路径（与 app.py 工作目录一致）
DEFAULT_DATA_PATH = Path(__file__).resolve().parent / "data" / "signal_samples.csv"


def rsrp_to_rgba(rsrp: float) -> tuple[int, int, int, int]:
    """
    按赛题要求将 RSRP(dBm) 映射为 RGBA。
    - RSRP > -90：绿色
    - RSRP < -110：红色
    - 介于两者之间：黄→橙过渡
    """
    if rsrp > -90:
        return (34, 197, 94, 220)
    if rsrp < -110:
        return (239, 68, 68, 220)
    t = (rsrp + 110) / 20.0
    t = max(0.0, min(1.0, t))
    return (255, int(200 * (1.0 - t)), int(50 * t), 220)


def load_signal_csv(path: str | Path | None = None) -> pd.DataFrame:
    """使用 pandas 读取路测 CSV。"""
    p = Path(path) if path is not None else DEFAULT_DATA_PATH
    df = pd.read_csv(p)
    expected = {
        "Latitude",
        "Longitude",
        "CellID",
        "Band",
        "RSRP_dBm",
        "SINR_dB",
        "TerminalType",
        "Download_Mbps",
    }
    missing = expected - set(df.columns)
    if missing:
        raise ValueError(f"CSV 缺少列: {missing}")
    return df


def attach_rsrp_colors(df: pd.DataFrame) -> pd.DataFrame:
    """为 pydeck 增加 r,g,b,a 列（ScatterplotLayer get_fill_color）。"""
    out = df.copy()
    rgba = out["RSRP_dBm"].apply(rsrp_to_rgba)
    out["r"] = rgba.apply(lambda x: x[0])
    out["g"] = rgba.apply(lambda x: x[1])
    out["b"] = rgba.apply(lambda x: x[2])
    out["a"] = rgba.apply(lambda x: x[3])
    return out


def filter_by_sidebar(
    df: pd.DataFrame,
    bands: list[str],
    rsrp_min: float,
    rsrp_max: float,
) -> pd.DataFrame:
    """按频段多选与 RSRP 闭区间筛选。"""
    if not bands:
        return df.iloc[0:0].copy()
    m = (
        df["Band"].isin(bands)
        & (df["RSRP_dBm"] >= rsrp_min)
        & (df["RSRP_dBm"] <= rsrp_max)
    )
    return df.loc[m].copy()


def band_cell_counts(df: pd.DataFrame) -> pd.Series:
    """各频段记录条数（近似「基站采样点数」）。"""
    return df["Band"].value_counts().sort_index()


def terminal_type_shares(df: pd.DataFrame) -> pd.Series:
    """终端类型占比（计数）。"""
    return df["TerminalType"].value_counts()
