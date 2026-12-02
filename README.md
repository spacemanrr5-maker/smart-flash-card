# Smart Flash Card — Minimal Edition

Fitur: dashboard modern, grafik aktivitas 7 hari, kartu belajar dengan animasi CSS, registrasi/login/logout, akun terpisah, dan mode gelap.

## Menjalankan
1. Ekstrak ZIP.
2. `pip install -r requirements.txt`
3. `streamlit run app.py`

## Deploy
Upload `app.py`, `database.py`, `requirements.txt` ke GitHub lalu deploy `app.py` di Streamlit Community Cloud.

Catatan:
- SQLite lokal pada hosting cloud dapat tidak permanen. Untuk data jangka panjang/multi-user gunakan database cloud seperti Supabase/PostgreSQL.
- Login ini contoh dasar aplikasi, bukan autentikasi produksi. Untuk aplikasi publik gunakan autentikasi terkelola, HTTPS, pembatasan percobaan login, dan pengelolaan secrets.
- Kartu lama yang belum memiliki user_id tidak otomatis masuk ke akun baru.
