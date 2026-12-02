# Smart Flash Card — Streamlit

Aplikasi flashcard berbasis Python dan Streamlit.

## Fitur
- Dashboard statistik
- Tambah, cari, edit, dan hapus kartu
- Mode belajar: balik kartu, navigasi, dan acak
- Mode kuis dan nilai otomatis
- Database SQLite

## Menjalankan lokal
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy ke Streamlit Community Cloud
Unggah isi folder ini ke GitHub. Di https://share.streamlit.io/, pilih Create app, repository, branch `main`, dan file `app.py`, lalu Deploy.

## Catatan database cloud
Versi ini menggunakan SQLite lokal. Penyimpanan file lokal di hosting cloud tidak dijamin permanen saat aplikasi dibangun ulang atau instance diganti. Untuk data online jangka panjang, gunakan database cloud seperti Supabase.
