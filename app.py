import pandas as pd
import plotly.express as px
import streamlit as st
from tampilan import tema, merek, banner, metrik, tahap
from data_utils import (
    load_data,
    filter_data,
    summarize,
    csv_bytes,
    DATA,
    fingerprint,
    stability,
    geography,
)

st.set_page_config(page_title="Meteorite Atlas | KDD", page_icon="☄️", layout="wide")
tema()
COLORS = [
    "#77B4F5",
    "#57BCB0",
    "#B094E5",
    "#F6B16E",
    "#F28EB8",
    "#4F7FC5",
    "#B45892",
    "#72819D",
    "#E57870",
    "#93B24D",
]
PALETTE = {f"K{i + 1}": c for i, c in enumerate(COLORS)}
ORDER = list(PALETTE)


def fmt(x, digits=0):
    return f"{x:,.{digits}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def tabel_data(df, **opsi):
    nama = {
        "id": "ID",
        "name": "Nama meteorit",
        "recclass": "Kelas",
        "nametype": "Jenis nama",
        "mass": "Massa (g)",
        "fall": "Status",
        "tahun_bersih": "Tahun",
        "reclat": "Lintang (°)",
        "reclong": "Bujur (°)",
        "klaster": "Klaster",
        "jarak_pusat": "Jarak pusat",
        "jumlah": "Jumlah",
        "persen": "Porsi (%)",
        "massa_tersedia": "Massa tercatat",
        "median_gram": "Median (g)",
        "contoh_terdekat": "Contoh terdekat",
        "catatan": "Catatan",
        "lokasi_unik": "Lokasi unik",
        "terbanyak_di_satu_titik": "Maks. per titik",
        "persen_catatan": "Catatan (%)",
        "persen_lokasi": "Lokasi (%)",
        "persen_di_selatan_60LS": "Selatan 60° LS (%)",
        "persen_Found": "Found (%)",
        "titik_terpadat": "Titik terpadat",
        "klaster_dalam_sampel": "Klaster dalam sampel",
        "inertia": "Inertia",
        "silhouette": "Silhouette",
        "tahap": "Tahap pembersihan",
    }
    st.dataframe(
        df,
        column_config={
            c: st.column_config.Column(nama[c], width=115)
            if c in ("recclass", "reclong", "reclat")
            else nama[c]
            for c in df.columns
            if c in nama
        },
        **opsi,
    )


def chart(fig, alt):
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        separators=",.",
        margin=dict(l=12, r=12, t=32, b=12),
        font=dict(size=13, color="#44506C"),
        hoverlabel=dict(bgcolor="white", font_color="#18233E"),
        barcornerradius=6,
    )
    st.plotly_chart(
        fig,
        theme=None,
        alt=alt,
        width="stretch",
        config={"displaylogo": False, "scrollZoom": False},
    )


@st.cache_data(show_spinner=False, max_entries=2)
def cached(digests):
    return load_data()


try:
    digests = fingerprint()
    d, p, a, e = cached(digests)
except (OSError, ValueError, KeyError, TypeError) as exc:
    st.error(
        f"Gagal membaca data: {exc}. Pastikan folder data berisi seluruh hasil Kaggle."
    )
    st.stop()

best = e.sort_values(["silhouette", "K"], ascending=[False, True]).iloc[0]
initial = int(a.loc[a.tahap.eq("Baris awal"), "jumlah"].iloc[0])
large = p.sort_values("jumlah", ascending=False).iloc[0]
small = p.sort_values("jumlah").iloc[0]
lo, hi = int(d.tahun_bersih.min()), int(d.tahun_bersih.max())

try:
    run = stability(d, e, digests[0])
except (KeyError, TypeError, ValueError, OSError, IndexError):
    run = None
k = int(best.K)
rentang = f"{int(e.K.min())}–{int(e.K.max())}"


def gambar(nama, alt):
    path = DATA / nama
    if path.is_file():
        st.image(str(path), width="stretch", alt=alt)
    else:
        st.warning(f"Grafik {nama} belum tersedia.")


merek()
st.sidebar.caption("KDD / K-Means · NASA Meteorite Landings")
st.sidebar.divider()
page = st.sidebar.radio(
    "Navigasi",
    [
        "Ringkasan",
        "Eksplorasi klaster",
        "Evaluasi model",
        "Tahapan KDD & review",
        "Data & unduhan",
    ],
)
if st.session_state.get("halaman_terakhir") != page:
    st.session_state.halaman_terakhir = page
    st.html(
        f"""<script>/* {page} */ document.querySelector('.stMain')?.scrollTo({{top:0,behavior:'instant'}});</script>""",
        unsafe_allow_javascript=True,
    )
st.sidebar.divider()
st.sidebar.subheader(":violet[:material/tune:] Filter eksplorasi")
clusters = st.sidebar.multiselect(
    "Klaster",
    sorted(d.klaster.unique().tolist()),
    default=sorted(d.klaster.unique().tolist()),
    format_func=lambda k: f"K{k}",
)
statuses = st.sidebar.multiselect(
    "Status pengamatan",
    sorted(d.fall.unique().tolist()),
    default=sorted(d.fall.unique().tolist()),
)
years = st.sidebar.slider("Rentang tahun", lo, hi, (lo, hi))
unknown = st.sidebar.checkbox("Sertakan tahun kosong", True)
mode = st.sidebar.selectbox(
    "Cari berdasarkan",
    ["Otomatis", "Nama", "ID"],
    help="Otomatis mencari ID persis untuk angka dan sebagian nama untuk teks. Pilih Nama untuk mencari angka dalam nama.",
)
query = st.sidebar.text_input("Cari nama meteorit / ID")
if mode == "ID" and query.strip() and not query.strip().isdecimal():
    st.sidebar.warning("Masukkan ID berupa angka.")
f = filter_data(d, clusters, statuses, years, unknown, query, mode)
st.sidebar.caption(
    f"{fmt(len(f))} dari {fmt(len(d))} catatan sesuai filter. Filter hanya berlaku pada halaman eksplorasi dan data."
)
st.sidebar.markdown("**Firda Noor Shabina**  \n2410010275 · 5M Reguler BJM")
st.sidebar.markdown(
    "[Sumber dataset Kaggle](https://www.kaggle.com/datasets/nasa/meteorite-landings)"
)

if page == "Ringkasan":
    banner(
        "Meteorite Atlas",
        "NASA  /  METEORITE LANDINGS",
        "Persebaran meteorit di Bumi berdasarkan hasil pengelompokan K-Means. Ringkasan mencakup seluruh data.",
    )
    metrik(
        ("data", "Data awal", fmt(initial), "Catatan NASA"),
        (
            "ok",
            "Data bersih",
            fmt(len(d)),
            f"{fmt(len(d) / initial * 100, 2)}% dipertahankan",
        ),
        ("group", "Klaster terpilih", k, f"Rentang K = {rentang}"),
        ("line", "Silhouette", fmt(best.silhouette, 4), "Skor tertinggi"),
    )
    left, right = st.columns([1.65, 1])
    with left.container(border=True, key="distribusi"):
        st.subheader(":blue[:material/bar_chart:] Distribusi klaster")
        v = p.sort_values("jumlah", ascending=True).copy()
        v["label"] = "K" + v.klaster.astype(str)
        fig = px.bar(
            v,
            x="jumlah",
            y="label",
            orientation="h",
            color="label",
            color_discrete_map=PALETTE,
            text=v.jumlah.map(fmt),
            labels={"jumlah": "Jumlah catatan", "label": "Klaster"},
            hover_data=["persen", "median_gram"],
        )
        fig.update_traces(
            textposition="outside",
            cliponaxis=False,
            hovertemplate="%{y} · %{text} catatan<extra></extra>",
        )
        fig.update_yaxes(title=None, categoryorder="total ascending", tickfont_size=14)
        fig.update_xaxes(title=None, visible=False)
        fig.update_layout(
            showlegend=False,
            bargap=0.37,
            height=326,
            xaxis_range=[0, int(v.jumlah.max() * 1.22)],
        )
        chart(fig, "Jumlah catatan setiap klaster")
    with right.container(border=True, key="sorotan"):
        st.html(
            '<h3 style="margin:0;padding:6px 0"><span style="color:#bb467a">✦</span> Temuan utama</h3>'
        )
        for row, label in [(large, "Terbesar"), (small, "Terkecil")]:
            tag = f"K{int(row.klaster)}"
            st.html(
                f'<div style="display:flex;align-items:center;gap:9px"><b style="background:{PALETTE[tag]}1c;color:#283456;padding:5px 10px;border-radius:8px">{tag}</b><span style="font-size:14px">{label}</span><b style="margin-left:auto">{fmt(row.jumlah)}</b></div><div style="height:7px;background:#eff1f8;border-radius:5px;margin:8px 0"><div style="background:{PALETTE[tag]};width:{row.persen}%;height:100%;border-radius:5px"></div></div><small style="color:#56617a">{fmt(row.persen, 2)}% dari data bersih</small>'
            )
        st.caption(
            f"Contoh terdekat ke pusat K{int(large.klaster)} · **{large.contoh_terdekat}**"
        )
        st.markdown("**Status pengamatan**")
        st.html(
            f"""<div style="display:flex;gap:8px;flex-wrap:wrap;font-weight:600;font-size:14px"><span style="background:#e0f0ff;color:#24599B;border-radius:8px;padding:5px 10px">Found · {fmt(d.fall.eq("Found").sum())}</span><span style="background:#ffe1ee;color:#92315c;border-radius:8px;padding:5px 10px">Fell · {fmt(d.fall.eq("Fell").sum())}</span></div>"""
        )
        st.caption("Found berarti ditemukan. Fell berarti teramati jatuh.")
    st.subheader("Mengapa jumlah catatan berbeda antarklaster?")
    geo = geography(d)
    utama = geo.iloc[0]
    st.write(
        f"Klaster {int(geo.index[0])} mencakup {fmt(utama.persen_catatan, 2)}% catatan dan {fmt(utama.persen_lokasi, 2)}% lokasi unik. Sebanyak {fmt(utama.persen_di_selatan_60LS, 2)}% catatannya berada di selatan 60° LS. Satu titik di {utama.titik_terpadat} saja memuat {fmt(utama.terbanyak_di_satu_titik)} catatan ({fmt(100 * utama.terbanyak_di_satu_titik / utama.catatan, 2)}% dari klaster)."
    )
    st.write(
        f"Secara keseluruhan, {fmt(100 * d.reclat.lt(-60).mean(), 2)}% catatan berada di selatan 60° LS. Lokasi berulang ikut memperbesar jumlah anggota klaster. Data ini tidak menjelaskan penyebab fisik konsentrasi tersebut."
    )
    tabel_data(
        geo.round(2).reset_index(),
        hide_index=True,
        alt="Perbandingan jumlah catatan, lokasi unik dan konsentrasi geografis per klaster",
    )
    st.caption(
        "Titik terpadat ditulis sebagai lintang, bujur dalam derajat. Jika ada beberapa titik dengan jumlah sama, tabel menampilkan satu contoh. Persen lokasi memakai seluruh lokasi unik sebagai penyebut. Label klaster tetap sama."
    )
    st.subheader("Sebaran geografis dari notebook")
    gambar(
        "sebaran.png",
        f"Sebaran lokasi seluruh klaster. Klaster {int(large.klaster)} memuat {fmt(large.jumlah)} catatan.",
    )
    st.caption(
        "Grafik dari notebook. Catatan pada lokasi yang sama dapat saling menutupi."
    )

elif page == "Eksplorasi klaster":
    banner(
        "Eksplorasi klaster",
        "PETA  /  GEOSPASIAL",
        "Gunakan filter di panel samping untuk menelusuri lokasi. Label klaster tetap mengikuti model awal.",
    )
    if f.empty:
        st.warning("Tidak ada data sesuai filter. Perluas pilihan di sidebar.")
    else:
        metrik(
            (
                "data",
                "Catatan terpilih",
                fmt(len(f)),
                f"{fmt(100 * len(f) / len(d), 2)}% dari data bersih",
            ),
            ("group", "Klaster terlihat", f.klaster.nunique(), f"Dari {k} klaster"),
            (
                "place",
                "Lokasi unik",
                fmt(len(f.drop_duplicates(["reclat", "reclong"]))),
                "Pasangan koordinat",
            ),
        )
        v = f.copy()
        v["Klaster"] = "K" + v.klaster.astype(str)
        v["Tahun"] = v.tahun_bersih.astype("string").fillna("Tidak tersedia")
        v["Massa (g)"] = v.mass.map(
            lambda x: fmt(x, 2) if pd.notna(x) else "Tidak tersedia"
        )
        with st.container(border=True, key="peta"):
            st.subheader("Peta koordinat interaktif")
            fig = px.scatter(
                v,
                x="reclong",
                y="reclat",
                color="Klaster",
                color_discrete_map=PALETTE,
                category_orders={"Klaster": ORDER},
                hover_name="name",
                hover_data={
                    "id": True,
                    "recclass": True,
                    "fall": True,
                    "Tahun": True,
                    "Massa (g)": True,
                    "reclat": ":.4f",
                    "reclong": ":.4f",
                },
                labels={
                    "reclong": "Bujur (°)",
                    "reclat": "Lintang (°)",
                    "recclass": "Kelas",
                    "fall": "Status",
                },
                render_mode="webgl",
            )
            fig.update_traces(marker={"size": 5, "opacity": 0.65})
            fig.update_xaxes(
                range=[-180, 180],
                dtick=45,
                zeroline=True,
                ticklabelstandoff=8,
                minallowed=-180,
                maxallowed=180,
            )
            fig.update_yaxes(
                range=[-90, 90], dtick=30, zeroline=True, minallowed=-90, maxallowed=90
            )
            fig.update_layout(
                height=424,
                legend=dict(
                    orientation="h",
                    entrywidth=0.18,
                    entrywidthmode="fraction",
                    font_size=12,
                    y=-0.22,
                    x=0.5,
                    xanchor="center",
                    title_text="",
                ),
            )
            chart(fig, "Persebaran koordinat meteorit sesuai filter")
            st.caption(
                "Arahkan kursor ke titik untuk melihat detail. Gunakan alat zoom untuk memisahkan lokasi yang berdekatan. Grafik ini dapat dibuka secara offline."
            )
        left, right = st.columns(2)
        with left.container(border=True, key="jumlah"):
            st.subheader("Jumlah per klaster")
            g = summarize(f)
            g["label"] = "K" + g.klaster.astype(str)
            fig = px.bar(
                g,
                x="label",
                y="jumlah",
                color="label",
                color_discrete_map=PALETTE,
                category_orders={"label": ORDER},
                labels={"label": "Klaster", "jumlah": "Jumlah catatan"},
            )
            fig.update_layout(showlegend=False, height=330)
            chart(fig, "Jumlah catatan per klaster sesuai filter")
        with right.container(border=True, key="status"):
            st.subheader("Status pengamatan")
            q = f.fall.value_counts().rename_axis("status").reset_index(name="jumlah")
            fig = px.pie(
                q,
                names="status",
                values="jumlah",
                hole=0.55,
                color="status",
                color_discrete_map={"Found": "#83B9F5", "Fell": "#F296BD"},
            )
            fig.update_layout(
                height=330,
                legend_title_text="Status",
                legend=dict(orientation="h", x=0.5, xanchor="center", y=-0.05),
            )
            chart(fig, "Proporsi Found dan Fell sesuai filter")
        st.subheader("Profil klaster berdasarkan filter")
        tabel_data(
            g.drop(columns="label").round({"persen": 2, "median_gram": 2}),
            hide_index=True,
            width="stretch",
            alt="Statistik klaster terpilih",
        )
        st.caption(
            "Persentase relatif terhadap data terpilih. Median massa mengabaikan nilai kosong; nilai nol dipertahankan seperti notebook."
        )
        st.subheader("Profil asli setiap klaster (seluruh data)")
        tabel_data(
            p.round({"persen": 2, "median_gram": 2, "reclat": 4, "reclong": 4}),
            hide_index=True,
            width="stretch",
            alt="Profil lengkap klaster dari notebook",
        )
        st.caption(
            "Contoh terdekat adalah catatan nyata yang paling dekat dengan pusat K-Means, bukan koordinat centroid itu sendiri."
        )

elif page == "Evaluasi model":
    banner(
        "Evaluasi model",
        "K-MEANS  /  VALIDASI",
        f"Bandingkan hasil seluruh kandidat K pada {fmt(len(d))} catatan. Filter eksplorasi tidak mengubah evaluasi.",
    )
    metrik(
        ("group", "K terbaik", k, f"Rentang K = {rentang}"),
        ("line", "Silhouette", fmt(best.silhouette, 4), "Pemisahan klaster"),
        ("data", "Inertia", fmt(best.inertia, 4), "Jumlah kuadrat jarak"),
    )
    left, right = st.columns(2)
    with left.container(border=True, key="inertia"):
        st.subheader("Kurva elbow")
        fig = px.line(
            e,
            x="K",
            y="inertia",
            markers=True,
            labels={"K": "Jumlah klaster", "inertia": "Inertia"},
        )
        fig.update_traces(
            line_color="#528ADC",
            line_width=3,
            marker_size=9,
        )
        fig.update_layout(height=320, margin_t=30)
        fig.add_vline(
            x=k,
            line_dash="dot",
            line_color="#6D5B99",
            annotation_text=f"K={k}",
            annotation_position="top left",
            annotation_bgcolor="#f4edff",
        )
        fig.update_xaxes(dtick=1)
        chart(fig, "Perubahan inertia menurut K")
    with right.container(border=True, key="silhouette"):
        st.subheader("Silhouette Score")
        fig = px.line(
            e,
            x="K",
            y="silhouette",
            markers=True,
            labels={"K": "Jumlah klaster", "silhouette": "Silhouette"},
        )
        fig.update_traces(
            line_color="#D75991",
            line_width=3,
            marker_size=9,
        )
        fig.update_layout(height=320, margin_t=30)
        fig.add_vline(
            x=k,
            line_dash="dot",
            line_color="#6D5B99",
            annotation_text=f"K={k}",
            annotation_position="top left",
            annotation_bgcolor="#f4edff",
        )
        fig.update_xaxes(dtick=1)
        chart(fig, "Perbandingan silhouette menurut K")
    tabel_data(
        e.round(4),
        width="stretch",
        alt="Evaluasi inertia dan silhouette",
        hide_index=True,
    )
    st.success(
        f"K = {k} memperoleh silhouette tertinggi ({fmt(best.silhouette, 4)}) di antara kandidat K={rentang}."
    )
    st.write(
        f"K-Means menggunakan {fmt(len(d))} catatan. Silhouette mengukur pemisahan klaster. Nilai tertinggi hanya berlaku untuk kandidat dan sampel yang diuji."
    )
    st.subheader("Kestabilan pilihan K")
    if run is None:
        st.warning(
            "Uji stabilitas belum tersedia atau berbeda dari CSV. Jalankan uji_stabilitas.py sesuai README."
        )
    else:
        meta, scores = run
        menang = scores.idxmax()
        st.write(
            f"Untuk setiap K, model dilatih dengan random_state={meta['seed']} dan n_init={meta['n_init']}. Setiap sampel berisi {fmt(meta['ukuran'])} catatan. Semua K dinilai pada sampel yang sama untuk tiap seed."
        )
        st.info(
            f"K={k} unggul pada {int((menang == k).sum())} dari {len(menang)} sampel. Skornya berkisar antara {fmt(scores.loc[k].min(), 4)} dan {fmt(scores.loc[k].max(), 4)}. Pengujian ini hanya memvariasikan sampel evaluasi. Inisialisasi model tetap."
        )
        tabel = (
            scores.rename(columns=lambda x: f"Seed {x}").rename_axis("K").reset_index()
        )
        tabel["Rata-rata"] = scores.mean(axis=1).to_numpy()
        tabel_data(
            tabel.round(5),
            hide_index=True,
            alt="Silhouette tiap kandidat K menurut seed sampel",
        )
    gambar(
        "evaluasi_k.png",
        f"Kurva inertia dan silhouette dari notebook dengan K terpilih {k}.",
    )

elif page == "Tahapan KDD & review":
    banner(
        "Tahapan KDD",
        "METODE  /  KUALITAS DATA",
        "Dari pemilihan koordinat hingga interpretasi hasil pengelompokan meteorit.",
    )
    st.markdown(
        f"**Jenis dataset** — tabular, multivariat, geospasial dan historis. **Metode** — unsupervised learning (clustering), tanpa label target. Terdapat {fmt(initial)} baris awal dan {len(d.columns.difference(['tahun_bersih', 'klaster', 'jarak_pusat']))} atribut sumber."
    )
    tahap(1, "Pemilihan data")
    st.write(
        "Atribut reclat dan reclong dipilih untuk mengelompokkan lokasi. Nama, ID, kelas, massa, tahun, status, dan atribut lainnya dipertahankan sebagai informasi deskriptif."
    )
    tahap(2, "Pembersihan data")
    tabel_data(
        a, width="stretch", alt="Audit jumlah catatan per tahap", hide_index=True
    )
    st.write(
        f"{fmt(initial - len(d))} catatan dikeluarkan pada tahap pemeriksaan duplikat dan koordinat. Terdapat {fmt(d.mass.isna().sum())} massa kosong dan {fmt(d.tahun_bersih.isna().sum())} tahun bersih kosong pada hasil ekspor. Keduanya tidak digunakan untuk pelatihan."
    )
    tahap(3, "Transformasi koordinat")
    st.latex(r"x=\cos\phi\cos\lambda,\quad y=\cos\phi\sin\lambda,\quad z=\sin\phi")
    st.write(
        "Lintang dan bujur dalam radian diubah ke tiga koordinat bola satuan. Jarak yang digunakan adalah jarak Euclidean tiga dimensi (chord distance), bukan kilometer."
    )
    tahap(4, "Pembentukan klaster")
    st.write(
        f"K-Means diuji pada rentang K={rentang}. Setiap catatan berbobot sama. Model terbaik dipilih menurut silhouette maksimum pada sampel yang sama."
    )
    tahap(5, "Interpretasi dan evaluasi")
    st.write(
        "Profil klaster, persentase, median massa, grafik sebaran, dan evaluasi diekspor dari notebook."
    )
    st.subheader("Keterbatasan dan catatan kualitas")
    st.markdown(f"""- Ada {fmt(len(d.drop_duplicates(["reclat", "reclong"])))} lokasi unik. Koordinat berulang menambah bobot lokasi tersebut dalam K-Means dan evaluasi.
- Aktivitas pencarian dan pelaporan memengaruhi persebaran catatan. Hasil ini tidak mengukur risiko jatuh meteorit.
- Ada {fmt(d.mass.eq(0).sum())} catatan bermassa nol. Verifikasi diperlukan untuk analisis fisik.
- K-Means cenderung membentuk kelompok kompak. Pilihan K dapat berubah menurut rentang uji dan sampel.
- Tahun penemuan dapat berbeda dari tahun jatuh.""")
    st.caption(
        "Aplikasi menggunakan label hasil ekspor. Tidak ada prediksi kejadian baru atau label wilayah yang dikarang."
    )

else:
    banner(
        "Data dan unduhan",
        "KATALOG  /  EKSPOR",
        "Tabel dan CSV pilihan mengikuti filter. Berkas eksperimen lengkap tersedia di bawah tabel.",
    )
    st.subheader(f":violet[:material/table_view:] {fmt(len(f))} catatan terpilih")
    cols = [
        "id",
        "name",
        "klaster",
        "fall",
        "tahun_bersih",
        "mass",
        "recclass",
        "reclat",
        "reclong",
        "nametype",
        "jarak_pusat",
    ]
    st.caption("Geser tabel ke kanan untuk melihat koordinat dan kolom lainnya.")
    tabel_data(
        f[cols],
        width="stretch",
        alt="Data meteorit sesuai filter",
        hide_index=True,
        height=388,
    )
    st.download_button(
        "Unduh CSV sesuai filter",
        csv_bytes(f),
        "meteorit_filter.csv",
        "text/csv",
        type="primary",
        icon=":material/download:",
    )
    st.subheader("Berkas eksperimen lengkap")
    sumber = [
        ("meteorit_berklaster.csv", "Data klaster", "text/csv"),
        ("profil_klaster.csv", "Profil klaster", "text/csv"),
        ("audit_pembersihan.csv", "Audit pembersihan", "text/csv"),
        ("evaluasi_k.csv", "Evaluasi K", "text/csv"),
        ("evaluasi_k.png", "Grafik evaluasi", "image/png"),
        ("sebaran.png", "Sebaran lokasi", "image/png"),
    ]
    if run is not None:
        sumber.append(("stabilitas.json", "Uji stabilitas", "application/json"))
    sumber.append(("nasa-dataset.ipynb", "Notebook Kaggle", "application/x-ipynb+json"))
    with st.container(key="unduhan"):
        for i, (name, label, mime) in enumerate(sumber):
            if i % 2 == 0:
                panel = st.columns(2)
            file = (DATA.parent if name.endswith(".ipynb") else DATA) / name
            if file.is_file():
                panel[i % 2].download_button(
                    f"{label} · {file.suffix[1:].upper()}",
                    file.read_bytes(),
                    name,
                    mime,
                    key=name,
                    icon=":material/download:",
                    width="stretch",
                )
            else:
                panel[i % 2].warning(f"{name} tidak tersedia.")

st.divider()
st.caption(
    "Firda Noor Shabina · 2410010275 · 5M Reguler BJM | NASA Meteorite Landings · KDD / K-Means"
)
