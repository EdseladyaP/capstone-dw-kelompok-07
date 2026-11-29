"""Aturan validasi Gold dan tabel rekonsiliasi (lanjutan aturan Silver Sprint 1).

Aturan keras: kunci panel unik, satu satuan per indikator, setiap sel Gold (nilai tidak kosong)
punya pasangan di Silver dengan nilai yang sama, dan setiap baris rekonsiliasi yang berpasangan
punya kategori. Setiap fungsi menerima (silver, gold) dan mengembalikan baris yang melanggar.

Gold pada pipeline ini berbentuk kamus beberapa tabel: panel provinsi-tahun, panel indikator,
tabel nasional, dan rekonsiliasi nasional. Aturan di bawah menyatukan sel-sel Gold ke satu bentuk
panjang dengan kunci baku `sumber + seri_kode + rincian + wilayah_kode + periode`, lalu
membandingkannya dengan Silver.
"""
import pandas as pd

from src import konfigurasi as K
from src import wilayah as W

KUNCI_PANEL = ["sumber", "seri_kode", "rincian", "wilayah_kode", "periode"]


def _rincian(nilai):
    """Terjemahkan label rincian Gold ke bentuk baku Silver."""
    teks = str(nilai).strip()
    return "total" if teks.casefold() in {"total", "tidak ada", ""} else teks


def _normalisasi(df):
    """Samakan nama kolom dan tipe sel Gold ke bentuk panel panjang baku."""
    d = df.copy()
    if "wilayah_kode" not in d and "wilayah_id" in d:
        d = d.rename(columns={"wilayah_id": "wilayah_kode"})
    if "periode" not in d and "tahun" in d:
        d = d.rename(columns={"tahun": "periode"})
    if "rincian" not in d:
        d["rincian"] = d["kategori"].map(_rincian) if "kategori" in d else "total"
    if "sumber" not in d:
        d["sumber"] = d["seri_kode"].map(lambda s: K.SERI.get(s, {}).get("sumber"))
    d["periode"] = d["periode"].astype(str)
    d["wilayah_kode"] = pd.to_numeric(d["wilayah_kode"], errors="coerce").astype("Int64")
    d["nilai"] = pd.to_numeric(d["nilai"], errors="coerce")
    return d[KUNCI_PANEL + ["nilai", "satuan"]]


def _panel(gold):
    """Semua sel Gold (provinsi dan nasional) sebagai panel panjang dengan kunci baku."""
    if not isinstance(gold, dict):
        return pd.DataFrame(columns=KUNCI_PANEL + ["nilai", "satuan"])
    bagian = []

    lama = gold.get("panel")
    if isinstance(lama, pd.DataFrame) and not lama.empty:
        bagian.append(_normalisasi(lama))

    detail = gold.get("panel_indikator_gold")
    if isinstance(detail, pd.DataFrame) and not detail.empty:
        bagian.append(_normalisasi(detail))

    nasional = gold.get("nasional_gold")
    if not isinstance(nasional, pd.DataFrame) or nasional.empty:
        nasional = gold.get("nasional")
    if isinstance(nasional, pd.DataFrame) and not nasional.empty:
        n = nasional.copy()
        if "wilayah_kode" not in n:
            n["wilayah_kode"] = W.INDONESIA
        bagian.append(_normalisasi(n))

    if not bagian:
        return pd.DataFrame(columns=KUNCI_PANEL + ["nilai", "satuan"])
    return pd.concat(bagian, ignore_index=True)


def _rekonsiliasi(gold):
    if not isinstance(gold, dict):
        return pd.DataFrame()
    for nama in ("rekonsiliasi_nasional", "rekonsiliasi"):
        r = gold.get(nama)
        if isinstance(r, pd.DataFrame) and not r.empty:
            return r
    return pd.DataFrame()


def kunci_panel_unik(silver, gold):
    """Kombinasi sumber + seri + rincian + wilayah + periode di Gold tidak kembar."""
    p = _panel(gold)
    if p.empty:
        return p
    kembar = p.duplicated(KUNCI_PANEL, keep=False)
    return p.loc[kembar, KUNCI_PANEL + ["nilai"]]


def satuan_satu_per_indikator(silver, gold):
    """Satu indikator (seri) hanya punya satu satuan di Gold."""
    p = _panel(gold)
    if p.empty:
        return p
    banyak = p.groupby("seri_kode")["satuan"].transform("nunique") > 1
    return p.loc[banyak, ["seri_kode", "rincian", "wilayah_kode", "periode", "satuan"]]


def sel_gold_ada_di_silver(silver, gold):
    """Setiap sel Gold yang bernilai harus punya pasangan (kunci dan nilai) di Silver."""
    p = _panel(gold)
    if p.empty:
        return p
    sel = p.loc[p["nilai"].notna(), KUNCI_PANEL + ["nilai"]].reset_index(drop=True)
    if sel.empty:
        return sel
    sel["_baris"] = range(len(sel))

    acuan = _normalisasi(silver)[KUNCI_PANEL + ["nilai"]]
    acuan = acuan.dropna(subset=["nilai"]).drop_duplicates()

    m = sel.merge(acuan, on=KUNCI_PANEL, how="left", indicator=True,
                  suffixes=("", "_silver"))
    cocok = m["_merge"].eq("both") & ((m["nilai"] - m["nilai_silver"]).abs() <= 1e-9)
    buruk = m.loc[~m["_baris"].isin(m.loc[cocok, "_baris"])]
    return buruk.drop_duplicates("_baris").drop(columns=["_baris", "_merge"])


def rekonsiliasi_punya_kategori(silver, gold):
    """Setiap baris rekonsiliasi yang berpasangan (kedua seri bernilai) wajib punya kategori."""
    r = _rekonsiliasi(gold)
    if r.empty:
        return r
    if "berpasangan" in r.columns:
        berpasangan = r["berpasangan"].fillna(False).astype(bool)
    elif "status_pasangan" in r.columns:
        berpasangan = r["status_pasangan"].astype(str).str.casefold().eq("berpasangan")
    else:
        return pd.DataFrame()
    if "kategori" not in r.columns:
        return r.loc[berpasangan]
    kosong = r["kategori"].isna() | r["kategori"].astype(str).str.strip().eq("")
    kolom = [k for k in ["id", "periode", "seri_utama", "seri_pembanding",
                         "nilai_utama", "nilai_pembanding", "status_pasangan"]
             if k in r.columns]
    return r.loc[berpasangan & kosong, kolom]


ATURAN = [
    ("kunci panel unik", "kombinasi sumber + seri + rincian + wilayah + periode di Gold tidak kembar",
     True, kunci_panel_unik),
    ("satuan satu per indikator", "satu indikator (seri) hanya punya satu satuan di Gold",
     True, satuan_satu_per_indikator),
    ("sel Gold punya pasangan di Silver", "setiap nilai Gold yang tidak kosong sama dengan baris Silver yang sepadan",
     True, sel_gold_ada_di_silver),
    ("rekonsiliasi berpasangan punya kategori", "setiap baris rekonsiliasi yang berpasangan punya kategori selisih",
     True, rekonsiliasi_punya_kategori),
]
