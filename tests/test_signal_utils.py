"""signal_utils 单元测试。"""

from pathlib import Path

import pandas as pd
import pytest

from signal_utils import (
    attach_rsrp_colors,
    band_cell_counts,
    filter_by_sidebar,
    load_signal_csv,
    rsrp_to_rgba,
    terminal_type_shares,
)

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "signal_samples.csv"


def test_load_signal_csv_reads_real_file():
    df = load_signal_csv(DATA_PATH)
    assert len(df) > 0
    assert "RSRP_dBm" in df.columns
    assert "Band" in df.columns


def test_rsrp_color_green_red_mid():
    assert rsrp_to_rgba(-80)[1] > 150  # green channel dominant
    assert rsrp_to_rgba(-115)[0] > 150  # red channel dominant
    mid = rsrp_to_rgba(-100)
    assert len(mid) == 4 and all(0 <= c <= 255 for c in mid[:3])


def test_filter_by_sidebar():
    df = load_signal_csv(DATA_PATH)
    bands = sorted(df["Band"].astype(str).unique())[:1]
    lo = float(df["RSRP_dBm"].min())
    hi = float(df["RSRP_dBm"].max())
    sub = filter_by_sidebar(df, bands, lo, hi)
    assert sub["Band"].nunique() <= 1
    assert len(sub) <= len(df)


def test_filter_empty_bands_returns_empty():
    df = load_signal_csv(DATA_PATH)
    empty = filter_by_sidebar(df, [], -200, 0)
    assert len(empty) == 0


def test_attach_rsrp_colors_columns():
    df = load_signal_csv(DATA_PATH).head(10)
    out = attach_rsrp_colors(df)
    assert {"r", "g", "b", "a"}.issubset(out.columns)


def test_band_and_terminal_aggregates():
    df = load_signal_csv(DATA_PATH)
    bc = band_cell_counts(df)
    tt = terminal_type_shares(df)
    assert isinstance(bc, pd.Series)
    assert isinstance(tt, pd.Series)
    assert bc.sum() == len(df)
    assert tt.sum() == len(df)
