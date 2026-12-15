"""Read and validate the actual Kaggle exports; no generated observations."""

from pathlib import Path
import pandas as pd
import numpy as np
import hashlib
import json

DATA = Path(__file__).resolve().parent / "data"

FILES = (
    "meteorit_berklaster.csv",
    "profil_klaster.csv",
    "audit_pembersihan.csv",
    "evaluasi_k.csv",
)


def fingerprint():
    return tuple(
        hashlib.sha256((DATA / name).read_bytes()).hexdigest() for name in FILES
    )


def stability(d, e, digest):
    path = DATA / "stabilitas.json"
    if not path.exists():
        return None
    meta = json.loads(path.read_text(encoding="utf-8"))
    if meta["sha256"] != digest or meta["K"] != e.K.tolist():
        return None
    scores = pd.DataFrame(meta["skor"], index=meta["K"], columns=meta["seeds"])
    if (
        not np.isfinite(scores).all().all()
        or not np.allclose(scores[meta["seed"]], e.silhouette)
        or not 1 < meta["ukuran"] <= len(d)
    ):
        return None
    return meta, scores


def geography(d):
    counts = d.groupby(["klaster", "reclat", "reclong"]).size()
    g = counts.groupby(level=0).agg(["sum", "size", "max"])
    g.columns = ["catatan", "lokasi_unik", "terbanyak_di_satu_titik"]
    g["persen_catatan"] = 100 * g.catatan / len(d)
    g["persen_lokasi"] = 100 * g.lokasi_unik / len(counts)
    g["persen_di_selatan_60LS"] = 100 * d.reclat.lt(-60).groupby(d.klaster).mean()
    g["persen_Found"] = 100 * d.fall.eq("Found").groupby(d.klaster).mean()
    titik = counts.groupby(level=0).idxmax()
    g["titik_terpadat"] = titik.map(lambda t: f"{t[1]:.5f}, {t[2]:.5f}")
    return g.sort_values("catatan", ascending=False)


def load_data():
    d = pd.read_csv(DATA / "meteorit_berklaster.csv")
    p = pd.read_csv(DATA / "profil_klaster.csv")
    a = pd.read_csv(DATA / "audit_pembersihan.csv")
    e = pd.read_csv(DATA / "evaluasi_k.csv")
    for tabel, nama, kolom in zip(
        [d, p, a, e],
        FILES,
        [
            "id name nametype recclass mass fall year geolocation tahun_bersih reclat reclong klaster jarak_pusat",
            "klaster jumlah persen median_gram massa_tersedia contoh_terdekat reclat reclong",
            "tahap jumlah",
            "K inertia silhouette",
        ],
    ):
        kurang = set(kolom.split()) - set(tabel)
        if kurang or tabel.empty:
            raise ValueError(f"{nama} kosong atau kolom kurang: {sorted(kurang)}")
    if (
        d[["id", "klaster", "name", "fall", "jarak_pusat"]].isna().any().any()
        or not d.fall.isin(["Found", "Fell"]).all()
        or d.tahun_bersih.isna().all()
    ):
        raise ValueError("Data identitas, status, tahun atau klaster tidak lengkap.")
    if (
        not e.K.is_unique
        or not e.silhouette.between(-1, 1).all()
        or not np.isfinite(e.inertia).all()
        or (e.inertia < 0).any()
    ):
        raise ValueError("Evaluasi K tidak valid.")
    e = e.sort_values("K").reset_index(drop=True)
    counts = d.groupby("klaster").size().sort_index()
    expected = p.set_index("klaster").jumlah.sort_index()
    if not counts.equals(expected):
        raise ValueError("Jumlah klaster CSV tidak sesuai dengan profil.")
    if (
        not d.id.is_unique
        or not (d.reclat.between(-90, 90) & d.reclong.between(-180, 180)).all()
        or ((d.reclat == 0) & (d.reclong == 0)).any()
    ):
        raise ValueError("ID atau koordinat tidak valid.")
    profil = p.set_index("klaster").sort_index()
    ringkas = summarize(d).set_index("klaster").sort_index()
    if not np.allclose(profil[ringkas.columns], ringkas, equal_nan=True):
        raise ValueError("Statistik profil berbeda dari data klaster.")
    audit = a.set_index("tahap").jumlah
    if (
        not audit.index.is_unique
        or (audit < 0).any()
        or int(audit["Baris untuk klaster"]) != len(d)
        or audit.drop("Baris awal").sum() != int(audit["Baris awal"])
    ):
        raise ValueError("Audit tidak konsisten dengan data.")
    best = e.sort_values(["silhouette", "K"], ascending=[False, True]).iloc[0]
    if best.K != len(counts) or not np.isclose((d.jarak_pusat**2).sum(), best.inertia):
        raise ValueError("K atau inertia tidak cocok dengan ekspor.")
    d["tahun_bersih"] = d["tahun_bersih"].astype("Int64")
    return d, p, a, e


def filter_data(
    d, clusters, statuses, years, include_unknown, query="", mode="Otomatis"
):
    valid_year = d.tahun_bersih.between(*years).fillna(False)
    if include_unknown:
        valid_year = valid_year | d.tahun_bersih.isna()
    keep = d.klaster.isin(clusters) & d.fall.isin(statuses) & valid_year
    if query.strip():
        q = query.strip()
        if mode == "ID" or (mode == "Otomatis" and q.isdecimal()):
            keep &= d.id.astype(str).eq(q)
        else:
            keep &= d.name.str.contains(q, case=False, regex=False, na=False)
    return d.loc[keep].copy()


def summarize(d):
    g = (
        d.groupby("klaster", sort=True)
        .agg(
            jumlah=("id", "size"),
            median_gram=("mass", "median"),
            massa_tersedia=("mass", "count"),
        )
        .reset_index()
    )
    g["persen"] = g.jumlah / len(d) * 100 if len(d) else 0.0
    return g.sort_values("jumlah", ascending=False)


def csv_bytes(d):
    return d.to_csv(index=False).encode("utf-8-sig")
