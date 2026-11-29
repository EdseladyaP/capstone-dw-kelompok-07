"""Aturan Gold dan rekonsiliasi diuji dengan data asli dan salinan yang sengaja dirusak."""
import numpy as np
import pandas as pd
import pytest

from src import wilayah as W
from src.validasi import gold as aturan_gold


def _rekonsiliasi_contoh():
    return pd.DataFrame({
        "id": ["P1", "P1", "P2"],
        "periode": ["2020", "2021", "2020"],
        "seri_utama": ["var1443", "var1443", "var417"],
        "seri_pembanding": ["SE.TER.ENRR", "SE.TER.ENRR", None],
        "nilai_utama": [1.0, np.nan, 12.0],
        "nilai_pembanding": [2.0, 2.0, np.nan],
        "status_pasangan": ["berpasangan", "tanpa pasangan", "tanpa pembanding"],
        "kategori": ["definisi berbeda", "cakupan berbeda", None],
    })


@pytest.fixture
def gold_contoh(silver_contoh):
    panel = (silver_contoh[aturan_gold.KUNCI_PANEL + ["nilai", "satuan"]]
             .drop_duplicates(aturan_gold.KUNCI_PANEL)
             .reset_index(drop=True))
    return {"panel": panel, "rekonsiliasi_nasional": _rekonsiliasi_contoh()}


@pytest.fixture
def gold_gaya_pipeline(silver_contoh):
    detail = silver_contoh[silver_contoh["wilayah_kode"] != W.INDONESIA].copy()
    detail = detail.rename(columns={"wilayah_kode": "wilayah_id", "periode": "tahun"})
    detail["kategori"] = detail["rincian"].map(lambda r: "Tidak ada" if r == "total" else r)
    nasional = silver_contoh[silver_contoh["wilayah_kode"] == W.INDONESIA].copy()
    return {"panel_indikator_gold": detail,
            "nasional_gold": nasional,
            "rekonsiliasi_nasional": _rekonsiliasi_contoh()}


def test_aturan_gold_lolos_pada_data_asli(silver_contoh, gold_contoh):
    for nama, _, keras, fungsi in aturan_gold.ATURAN:
        if keras:
            assert fungsi(silver_contoh, gold_contoh).empty, nama


def test_aturan_gold_lolos_pada_bentuk_keluaran_pipeline(silver_contoh, gold_gaya_pipeline):
    for nama, _, keras, fungsi in aturan_gold.ATURAN:
        if keras:
            assert fungsi(silver_contoh, gold_gaya_pipeline).empty, nama


def test_kunci_panel_kembar_tertangkap(silver_contoh, gold_contoh):
    p = pd.concat([gold_contoh["panel"], gold_contoh["panel"].iloc[[0]]], ignore_index=True)
    assert not aturan_gold.kunci_panel_unik(silver_contoh, {**gold_contoh, "panel": p}).empty


def test_satuan_kedua_per_indikator_tertangkap(silver_contoh, gold_contoh):
    p = gold_contoh["panel"].copy()
    p.loc[p.index[0], "satuan"] = "satuan_lain"
    assert not aturan_gold.satuan_satu_per_indikator(silver_contoh, {**gold_contoh, "panel": p}).empty


def test_sel_gold_tanpa_pasangan_silver_tertangkap(silver_contoh, gold_contoh):
    p = gold_contoh["panel"].copy()
    p.loc[p.index[0], "periode"] = "1900"
    assert not aturan_gold.sel_gold_ada_di_silver(silver_contoh, {**gold_contoh, "panel": p}).empty


def test_sel_gold_bernilai_berbeda_tertangkap(silver_contoh, gold_contoh):
    p = gold_contoh["panel"].copy()
    p.loc[p.index[0], "nilai"] = p.loc[p.index[0], "nilai"] + 1
    assert not aturan_gold.sel_gold_ada_di_silver(silver_contoh, {**gold_contoh, "panel": p}).empty


def test_rekonsiliasi_tanpa_kategori_tertangkap(silver_contoh, gold_contoh):
    r = gold_contoh["rekonsiliasi_nasional"].copy()
    berpasangan = r.index[r["status_pasangan"] == "berpasangan"]
    assert len(berpasangan) > 0
    r.loc[berpasangan[0], "kategori"] = ""
    assert not aturan_gold.rekonsiliasi_punya_kategori(
        silver_contoh, {**gold_contoh, "rekonsiliasi_nasional": r}).empty
