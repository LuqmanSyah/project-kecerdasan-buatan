"""Buat tiga peta dari data Olist dan data fitur proyek."""

import json
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, MultipleLocator

from fitur import haversine_km

FOLDER_PROYEK = Path(__file__).resolve().parent
FOLDER_GAMBAR = FOLDER_PROYEK / "images"
DATASET_OLIST = "olistbr/brazilian-ecommerce/versions/2"
WARNA_PEMBELI = "#b94822"
WARNA_PENJUAL = "#17628c"
WARNA_RUTE = "#13746d"


def format_angka(nilai, desimal=0):
    return f"{nilai:,.{desimal}f}".translate(str.maketrans(",.", ".,"))


def muat_prefix_olist():
    folder = Path.home() / ".cache/kagglehub/datasets" / DATASET_OLIST
    if not folder.is_dir():
        import kagglehub

        folder = Path(kagglehub.dataset_download(DATASET_OLIST))

    prefix = {}
    for peran, nama in (("Pembeli", "customer"), ("Penjual", "seller")):
        berkas = next(folder.rglob(f"olist_{nama}s_dataset.csv"))
        kolom = f"{nama}_zip_code_prefix"
        data = pd.read_csv(berkas, usecols=[kolom], dtype={kolom: str})
        prefix[peran] = data[kolom].dropna().str.zfill(5).unique()
    return prefix


def atur_sumbu_peta(ax, koordinat, ukuran_titik=3):
    ax.scatter(
        koordinat["lng"], koordinat["lat"], s=ukuran_titik, color="#cbd0d4",
        alpha=0.65, linewidths=0, zorder=2,
    )
    ax.set_aspect("equal")
    ax.set_axisbelow(True)
    ax.set_facecolor("#fafbfc")
    ax.grid(color="#e4e8eb", linewidth=0.7)
    ax.tick_params(labelsize=8, length=3, color="#8a959d")
    for tepi in ax.spines.values():
        tepi.set_color("#aeb7be")


def gambar_latar_brasil(ax, koordinat):
    atur_sumbu_peta(ax, koordinat)
    ax.set_xlim(koordinat["lng"].min() - 1.5, koordinat["lng"].max() + 1.5)
    ax.set_ylim(koordinat["lat"].min() - 1.5, koordinat["lat"].max() + 1.5)
    ax.xaxis.set_major_locator(MultipleLocator(10))
    ax.yaxis.set_major_locator(MultipleLocator(10))
    ax.set_xlabel("Bujur (°)")
    ax.set_ylabel("Lintang (°)")


def simpan_gambar(fig, nama_file):
    fig.savefig(FOLDER_GAMBAR / nama_file, dpi=150, bbox_inches="tight")
    plt.close(fig)


def peta_sebaran(koordinat, prefix):
    fig, sumbu = plt.subplots(1, 2, figsize=(11, 5.5), layout="constrained")
    fig.suptitle("Sebaran lokasi pembeli dan penjual di Brasil", fontsize=16, weight="bold")

    for ax, (peran, warna) in zip(
        sumbu, (("Pembeli", WARNA_PEMBELI), ("Penjual", WARNA_PENJUAL))
    ):
        gambar_latar_brasil(ax, koordinat)
        lokasi = koordinat.loc[koordinat.index.isin(prefix[peran])]
        ax.scatter(
            lokasi["lng"], lokasi["lat"], s=7, color=warna,
            alpha=0.58, linewidths=0, zorder=3,
        )
        jumlah = format_angka(len(prefix[peran]))
        ax.set_title(f"{peran} · {jumlah} prefix unik", fontsize=12, pad=9)
        print(
            f"{peran}: {jumlah} prefix unik "
            f"({format_angka(len(lokasi))} dengan koordinat)"
        )

    simpan_gambar(fig, "peta_sebaran_lokasi.png")


def peta_keterlambatan(koordinat, ringkasan):
    fig, ax = plt.subplots(figsize=(8.8, 7.2), layout="constrained")
    gambar_latar_brasil(ax, koordinat)
    ax.set_title("Keterlambatan pesanan menurut negara bagian pembeli", weight="bold", pad=14)

    ukuran = 26 + 0.010 * ringkasan["jumlah_pesanan"]
    lingkaran = ax.scatter(
        ringkasan["lng"], ringkasan["lat"], s=ukuran,
        c=ringkasan["persen_terlambat"], cmap="YlOrRd", vmin=0,
        edgecolors="#5d3a2c", linewidths=0.65, zorder=3,
    )
    skala = fig.colorbar(
        lingkaran, ax=ax, shrink=0.74, pad=0.06,
        format=FuncFormatter(lambda nilai, _: format_angka(nilai, 1)),
    )
    skala.set_label("Pesanan terlambat (%)")
    skala.outline.set_linewidth(0.5)

    # Geser label di sekitar lingkaran yang berdekatan.
    offset = {
        "AL": (9, 1), "DF": (7, 6), "GO": (-8, -8), "PB": (9, 1),
        "PE": (-9, 0), "PR": (-10, -3), "RN": (9, 2), "SC": (8, -4),
    }
    for kode, baris in ringkasan.iterrows():
        dx, dy = offset.get(kode, (ukuran[kode] ** 0.5 / 2 + 4, 0))
        ax.annotate(
            kode, (baris["lng"], baris["lat"]), xytext=(dx, dy),
            textcoords="offset points", ha="left" if dx > 0 else "right",
            va="center", fontsize=8, color="#20272d", zorder=4,
        )

    besar_contoh = (100, 5_000, 40_000)
    contoh = [
        ax.scatter([], [], s=26 + 0.010 * jumlah, facecolors="#f8f5f1",
                   edgecolors="#5d3a2c", linewidths=0.65, label=format_angka(jumlah))
        for jumlah in besar_contoh
    ]
    ax.legend(
        handles=contoh, title="Jumlah pesanan", loc="lower left",
        fontsize=8, title_fontsize=8, labelspacing=1.15, borderpad=0.9,
    )
    simpan_gambar(fig, "peta_keterlambatan_negara_bagian.png")


def gambar_rute(ax, penjual, pembeli, tampilkan_legenda=False):
    for lokasi in pembeli:
        ax.plot(
            [penjual["lng"], lokasi["lng"]], [penjual["lat"], lokasi["lat"]],
            color=WARNA_RUTE, linewidth=1.8, zorder=3,
        )
    ax.scatter(
        [lokasi["lng"] for lokasi in pembeli], [lokasi["lat"] for lokasi in pembeli],
        color=WARNA_PEMBELI, marker="D", s=48, edgecolors="white",
        linewidths=0.8, zorder=4, label="Pembeli",
    )
    ax.scatter(
        penjual["lng"], penjual["lat"], color=WARNA_PENJUAL, marker="s", s=55,
        edgecolors="white", linewidths=0.8, zorder=5, label="Penjual",
    )
    if tampilkan_legenda:
        pegangan, label = ax.get_legend_handles_labels()
        ax.legend(pegangan[::-1], label[::-1], loc="lower right", borderpad=0.8)


def peta_contoh_rute(koordinat):
    penjual = koordinat.loc["01310"]
    pembeli_sp = koordinat.loc["04029"]
    pembeli_ma = koordinat.loc["65010"]
    jarak_sp, jarak_ma = [
        format_angka(haversine_km(penjual["lat"], penjual["lng"], tujuan["lat"], tujuan["lng"]), 2)
        for tujuan in (pembeli_sp, pembeli_ma)
    ]

    fig, ax = plt.subplots(figsize=(9, 8.4), layout="constrained")
    gambar_latar_brasil(ax, koordinat)
    ax.set_title("Contoh rute pengiriman dari São Paulo", weight="bold", pad=14)
    gambar_rute(ax, penjual, [pembeli_sp, pembeli_ma], tampilkan_legenda=True)
    ax.annotate(
        f"SP → MA · {jarak_ma} km\n65010 · São Luís",
        (pembeli_ma["lng"], pembeli_ma["lat"]), xytext=(11, 8),
        textcoords="offset points", va="bottom", color="#183c3a", fontsize=9,
        bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.92, "pad": 3},
    )

    zoom = ax.inset_axes([0.035, 0.07, 0.37, 0.29])
    atur_sumbu_peta(zoom, koordinat, ukuran_titik=8)
    zoom.set_xlim(pembeli_sp["lng"] - 0.042, penjual["lng"] + 0.068)
    zoom.set_ylim(pembeli_sp["lat"] - 0.022, penjual["lat"] + 0.022)
    # Label sumbu inset disembunyikan agar tidak menumpuk dengan sumbu peta utama.
    zoom.set_xticks([])
    zoom.set_yticks([])
    zoom.set_xlabel("")
    zoom.set_ylabel("")
    zoom.set_title("Pembesaran São Paulo", fontsize=9, weight="bold", pad=6)
    gambar_rute(zoom, penjual, [pembeli_sp])
    zoom.annotate(
        f"SP → SP · {jarak_sp} km",
        ((penjual["lng"] + pembeli_sp["lng"]) / 2, (penjual["lat"] + pembeli_sp["lat"]) / 2),
        xytext=(12, 0), textcoords="offset points", va="center",
        color="#183c3a", fontsize=8.5,
        bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.92, "pad": 2},
    )
    for kode, titik in (("01310", penjual), ("04029", pembeli_sp)):
        zoom.annotate(
            kode, (titik["lng"], titik["lat"]), xytext=(8, 0),
            textcoords="offset points", va="center", fontsize=8,
            bbox={"facecolor": "white", "edgecolor": "none", "alpha": 0.9, "pad": 1},
        )
    ax.indicate_inset_zoom(zoom, edgecolor="#68737c", linewidth=0.9)

    simpan_gambar(fig, "peta_contoh_rute.png")
    print(f"SP → SP (01310 → 04029): {jarak_sp} km")
    print(f"SP → MA (01310 → 65010): {jarak_ma} km")


def main():
    plt.rcParams.update({
        "text.color": "#20272d",
        "axes.labelcolor": "#35434c",
        "xtick.color": "#35434c",
        "ytick.color": "#35434c",
    })
    koordinat = pd.read_csv(
        FOLDER_PROYEK / "models/koordinat_kode_pos.csv", dtype={"prefix": str}
    ).set_index("prefix")
    referensi = json.loads((FOLDER_PROYEK / "models/referensi.json").read_text(encoding="utf-8"))
    posisi = pd.DataFrame.from_dict(
        referensi["koordinat_negara_bagian"], orient="index", columns=["lat", "lng"]
    )
    data = pd.read_csv(
        FOLDER_PROYEK / "data/dataset_fitur.csv.gz",
        usecols=["terlambat", "negara_bagian_pembeli", "negara_bagian_penjual"],
    )
    ringkasan = data.groupby("negara_bagian_pembeli")["terlambat"].agg(
        jumlah_pesanan="size", persen_terlambat="mean"
    )
    ringkasan["persen_terlambat"] *= 100

    peta_sebaran(koordinat, muat_prefix_olist())
    peta_keterlambatan(koordinat, ringkasan.join(posisi))
    peta_contoh_rute(koordinat)

    persen_sp = data["negara_bagian_penjual"].eq("SP").mean() * 100
    print(f"Pesanan dengan penjual utama di SP: {format_angka(persen_sp, 2)}%")
    print()
    print("| Negara bagian pembeli | Jumlah pesanan | Pesanan terlambat |")
    print("| --- | ---: | ---: |")
    for kode, baris in ringkasan.iterrows():
        jumlah = format_angka(baris["jumlah_pesanan"])
        persen = format_angka(baris["persen_terlambat"], 2)
        print(f"| {kode} | {jumlah} | {persen}% |")


if __name__ == "__main__":
    main()
