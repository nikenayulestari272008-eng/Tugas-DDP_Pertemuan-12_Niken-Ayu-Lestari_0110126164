import pandas as pd
import streamlit as st

st.set_page_config(page_title="Dashboard Peminjaman Buku", layout="wide")


@st.cache_data
def muat_data(sumber_data) -> pd.DataFrame:
    """Membaca CSV jadwal dan jumlah peminjam buku serta merapikan tipe data."""
    df = pd.read_csv(sumber_data)
    df.columns = [kolom.strip() for kolom in df.columns]
    df["jumlah_peminjam"] = pd.to_numeric(df["jumlah_peminjam"], errors="coerce").fillna(0)
    df["durasi_hari"] = pd.to_numeric(df["durasi_hari"], errors="coerce").fillna(0)
    return df


def filter_data(df: pd.DataFrame, hari_dipilih: list[str], kategori_dipilih: list[str]) -> pd.DataFrame:
    """Menyaring data peminjaman berdasarkan hari dan kategori buku."""
    hasil = df.copy()
    if hari_dipilih:
        hasil = hasil[hasil["hari"].isin(hari_dipilih)]
    if kategori_dipilih:
        hasil = hasil[hasil["kategori_buku"].isin(kategori_dipilih)]
    return hasil


def main() -> None:
    st.title("Dashboard Jadwal & Jumlah Peminjam Buku")
    st.caption("Rekap jadwal peminjaman harian dan jumlah peminjam per judul buku.")

    # Sidebar: Upload CSV & Filter
    st.sidebar.header("Filter Data")
    file_upload = st.sidebar.file_uploader("Unggah CSV baru (opsional)", type="csv")

    if file_upload is not None:
        df = muat_data(file_upload)
    else:
        df = muat_data("peminjam_buku.csv")

    urutan_hari = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
    daftar_hari = [h for h in urutan_hari if h in df["hari"].dropna().unique().tolist()]
    sisa_hari = [h for h in df["hari"].dropna().unique().tolist() if h not in daftar_hari]
    opsi_hari = daftar_hari + sorted(sisa_hari)

    opsi_kategori = sorted(df["kategori_buku"].dropna().unique().tolist())

    hari_terpilih = st.sidebar.multiselect(
        "Hari Jadwal",
        options=opsi_hari,
        default=opsi_hari,
    )
    kategori_terpilih = st.sidebar.multiselect(
        "Kategori Buku",
        options=opsi_kategori,
        default=opsi_kategori,
    )

    data_terfilter = filter_data(df, hari_terpilih, kategori_terpilih)

    # Penanganan jika hasil filter kosong
    if len(data_terfilter) == 0:
        st.warning("Tidak ada data peminjaman yang sesuai dengan filter. Silakan pilih hari atau kategori lain.")
        return

    # 2 Metric Utama 
    total_peminjam = int(data_terfilter["jumlah_peminjam"].sum())
    rata_rata_peminjam = round(float(data_terfilter["jumlah_peminjam"].mean()), 1)

    kol1, kol2 = st.columns(2)
    kol1.metric("Total Peminjam", total_peminjam)
    kol2.metric("Rata-rata Peminjam per Jadwal", rata_rata_peminjam)

    # 1 Grafik Utama: Jumlah Peminjam per Judul Buku 
    st.subheader("Jumlah Peminjam per Judul Buku")
    rekap_buku = (
        data_terfilter.groupby("judul_buku", as_index=False)["jumlah_peminjam"]
        .sum()
        .sort_values("jumlah_peminjam", ascending=False)
    )
    st.bar_chart(rekap_buku, x="judul_buku", y="jumlah_peminjam")

    # Tabel Data 
    with st.expander("Lihat Tabel Jadwal & Peminjaman"):
        st.dataframe(data_terfilter, use_container_width=True)


if __name__ == "__main__":
    main()