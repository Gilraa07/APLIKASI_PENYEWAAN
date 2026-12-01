import hashlib
import streamlit as st
from supabase import create_client, Client
from menu import tampilkan_menu

st.set_page_config(page_title="Aplikasi Penyewaan", layout="wide")

SUPABASE_URL = "https://xurnmmxzqtztjzhtqojg.supabase.co"
SUPABASE_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6Inh1cm5tbXh6cXR6dGp6aHRxb2pnIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTYxMzAzMjMsImV4cCI6MjExMTcwNjMyM30.XaWQqLMiMqkeoo4cJfguYThjmmolY2CP9sgjqU6HxAI"


def get_supabase():
    if "MASUKKAN_" in SUPABASE_URL or "MASUKKAN_" in SUPABASE_KEY:
        raise ValueError("Isi dulu SUPABASE_URL dan SUPABASE_KEY di login.py.")
    return create_client(SUPABASE_URL, SUPABASE_KEY)


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def init_session():
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
    if "user_id" not in st.session_state:
        st.session_state["user_id"] = None
    if "nama_user" not in st.session_state:
        st.session_state["nama_user"] = None
    if "username" not in st.session_state:
        st.session_state["username"] = None


def halaman_auth(supabase):
    st.title("Sistem Login & Register - Aplikasi Penyewaan")
    tab_login, tab_register = st.tabs(["Login", "Register"])

    with tab_login:
        st.subheader("Masuk ke Akun")
        with st.form("form_login"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submit_login = st.form_submit_button("Login")

        if submit_login:
            if not username.strip() or not password:
                st.error("Username dan password wajib diisi.")
            else:
                try:
                    res = (
                        supabase.table("users")
                        .select("id, nama, username, password")
                        .eq("username", username.strip())
                        .limit(1)
                        .execute()
                    )
                    user = res.data[0] if res.data else None

                    if user and user["password"] == hash_password(password):
                        st.session_state["logged_in"] = True
                        st.session_state["user_id"] = user["id"]
                        st.session_state["nama_user"] = user["nama"]
                        st.session_state["username"] = user["username"]
                        st.success("Login berhasil!")
                        st.rerun()
                    else:
                        st.error("Login gagal: username atau password salah.")
                except Exception as e:
                    st.error(f"Terjadi kesalahan koneksi Supabase: {e}")

    with tab_register:
        st.subheader("Daftar Akun Baru")
        with st.form("form_register", clear_on_submit=True):
            nama = st.text_input("Nama Lengkap")
            reg_username = st.text_input("Username Baru")
            reg_password = st.text_input("Password Baru", type="password")
            submit_register = st.form_submit_button("Register")

        if submit_register:
            if not nama.strip() or not reg_username.strip() or not reg_password:
                st.error("Nama, username, dan password wajib diisi.")
            else:
                try:
                    cek = (
                        supabase.table("users")
                        .select("id")
                        .eq("username", reg_username.strip())
                        .execute()
                    )
                    if cek.data:
                        st.error("Username sudah digunakan. Silakan pilih username lain.")
                    else:
                        payload = {
                            "nama": nama.strip(),
                            "username": reg_username.strip(),
                            "password": hash_password(reg_password),
                        }
                        supabase.table("users").insert(payload).execute()
                        st.success("Registrasi berhasil! Silakan pindah ke tab Login.")
                except Exception as e:
                    st.error(f"Gagal mendaftarkan akun: {e}")


def main():
    init_session()
    try:
        supabase = get_supabase()
    except Exception as e:
        st.error(f"Konfigurasi Supabase belum lengkap: {e}")
        return

    if st.session_state["logged_in"]:
        tampilkan_menu(supabase)
    else:
        halaman_auth(supabase)


if __name__ == "__main__":
    main()