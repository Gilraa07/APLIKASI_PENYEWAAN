import pandas as pd
import streamlit as st


def tampilkan_menu(supabase):
    if not st.session_state.get("logged_in"):
        st.warning("Silakan login terlebih dahulu untuk mengakses menu.")
        return

    user_id = st.session_state.get("user_id")
    nama_user = st.session_state.get("nama_user", "Pengguna")
    username_user = st.session_state.get("username", "")

    st.sidebar.title("Navigasi Aplikasi")
    st.sidebar.write(f"Login sebagai: **{nama_user}** (@{username_user})")

    pilihan_menu = st.sidebar.radio(
        "Pilih Menu",
        ["Dashboard / Beranda", "Tambah / Input Data", "Lihat Data", "Logout"],
    )

    if pilihan_menu == "Logout":
        st.session_state["logged_in"] = False
        st.session_state["user_id"] = None
        st.session_state["nama_user"] = None
        st.session_state["username"] = None
        st.success("Anda telah berhasil logout.")
        st.rerun()

    elif pilihan_menu == "Dashboard / Beranda":
        st.title("Aplikasi Manajemen Penyewaan")
        st.subheader(f"Selamat datang, {nama_user}!")
        st.write(
            "Aplikasi ini membantu mencatat data transaksi penyewaan barang "
            "dan menyimpannya ke database Supabase."
        )

        try:
            res = (
                supabase.table("penyewaan")
                .select("biaya")
                .eq("user_id", user_id)
                .execute()
            )
            data = res.data or []
            jumlah_sewa = len(data)
            total_biaya = sum(float(row.get("biaya", 0) or 0) for row in data)

            col1, col2 = st.columns(2)
            col1.metric("Total Transaksi Sewa", jumlah_sewa)
            col2.metric("Total Biaya Sewa", f"Rp {total_biaya:,.0f}")
        except Exception as e:
            st.error(f"Gagal memuat ringkasan data: {e}")

    elif pilihan_menu == "Tambah / Input Data":
        st.title("Tambah Data Penyewaan")

        with st.form("form_tambah_sewa", clear_on_submit=True):
            kode_sewa = st.text_input("Kode Sewa", placeholder="Contoh: SW-001")
            nama_barang = st.text_input("Nama Barang", placeholder="Contoh: Kamera DSLR")
            penyewa = st.text_input("Nama Penyewa", placeholder="Contoh: Budi Santoso")
            tanggal_sewa = st.date_input("Tanggal Sewa")
            biaya = st.number_input("Biaya Sewa (Rp)", min_value=0.0, step=5000.0, format="%.2f")

            simpan = st.form_submit_button("Simpan Data")

        if simpan:
            if not kode_sewa.strip() or not nama_barang.strip() or not penyewa.strip():
                st.error("Kode sewa, nama barang, dan nama penyewa wajib diisi.")
            elif biaya <= 0:
                st.error("Biaya sewa harus lebih dari 0.")
            else:
                try:
                    payload = {
                        "user_id": user_id,
                        "kode_sewa": kode_sewa.strip(),
                        "nama_barang": nama_barang.strip(),
                        "penyewa": penyewa.strip(),
                        "tanggal_sewa": tanggal_sewa.isoformat(),
                        "biaya": float(biaya),
                    }
                    supabase.table("penyewaan").insert(payload).execute()
                    st.success("Data penyewaan berhasil disimpan ke Supabase!")
                except Exception as e:
                    st.error(f"Gagal menyimpan data (pastikan Kode Sewa unik): {e}")

    elif pilihan_menu == "Lihat Data":
        st.title("Data Penyewaan Tersimpan")

        try:
            res = (
                supabase.table("penyewaan")
                .select("kode_sewa, nama_barang, penyewa, tanggal_sewa, biaya")
                .eq("user_id", user_id)
                .order("id", desc=True)
                .execute()
            )
            rows = res.data or []

            if rows:
                df = pd.DataFrame(rows).rename(
                    columns={
                        "kode_sewa": "Kode Sewa",
                        "nama_barang": "Nama Barang",
                        "penyewa": "Penyewa",
                        "tanggal_sewa": "Tanggal",
                        "biaya": "Biaya",
                    }
                )
                st.dataframe(df, use_container_width=True)
            else:
                st.info("Belum ada data penyewaan yang tersimpan untuk akun ini.")
        except Exception as e:
            st.error(f"Gagal mengambil data dari Supabase: {e}")