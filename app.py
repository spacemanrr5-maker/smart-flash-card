import random
import streamlit as st
import database

st.set_page_config(page_title="Smart Flash Card", page_icon="🗂️", layout="wide")
database.init_db()

st.markdown("""
<style>
.stApp {background:#f4f7fc}
[data-testid="stSidebar"] {background:#172b4d}
[data-testid="stSidebar"] * {color:white !important}
.hero {padding:1.5rem;border-radius:16px;background:linear-gradient(120deg,#1d3c70,#356ae6);color:white}
.flashcard {background:white;border:1px solid #e3eaf5;border-radius:18px;padding:3rem 2rem;min-height:220px;text-align:center}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("🗂️ Smart Flash Card")
st.sidebar.caption("BELAJAR LEBIH MUDAH")
page = st.sidebar.radio("Navigasi", ["Dashboard", "Tambah Kartu", "Koleksi Kartu", "Mulai Belajar", "Mode Kuis"])

def cards():
    return database.get_cards()

def dashboard():
    st.markdown('<div class="hero"><h1>Smart Flash Card</h1><p>Belajar lebih mudah dengan kartu tanya jawab digital.</p></div>', unsafe_allow_html=True)
    total, categories, studied = database.get_stats()
    a,b,c = st.columns(3)
    a.metric("Total Kartu", total)
    b.metric("Kategori", categories)
    c.metric("Pernah Dipelajari", studied)
    st.subheader("Kartu terbaru")
    for card in cards()[:5]:
        with st.container(border=True):
            st.caption(card["category"])
            st.write(card["question"])
    if not cards():
        st.info("Belum ada kartu. Tambahkan kartu pertamamu melalui menu Tambah Kartu.")

def add_card():
    st.title("➕ Tambah Flash Card")
    with st.form("add", clear_on_submit=True):
        q = st.text_area("Pertanyaan / bagian depan")
        a = st.text_area("Jawaban / bagian belakang")
        cat = st.text_input("Kategori", "Umum")
        if st.form_submit_button("Simpan Kartu", type="primary"):
            if q.strip() and a.strip():
                database.add_card(q, a, cat or "Umum")
                st.success("Kartu berhasil disimpan!")
            else:
                st.error("Pertanyaan dan jawaban wajib diisi.")

def collection():
    st.title("📚 Koleksi Kartu")
    search = st.text_input("Cari kartu")
    data = cards()
    if search:
        s = search.casefold()
        data = [x for x in data if s in x["question"].casefold() or s in x["answer"].casefold() or s in x["category"].casefold()]
    for card in data:
        with st.container(border=True):
            st.caption(f'#{card["id"]} • {card["category"]}')
            st.write("**Pertanyaan:**", card["question"])
            with st.expander("Lihat jawaban"):
                st.write(card["answer"])
            e1,e2 = st.columns(2)
            with e1:
                with st.popover("Edit"):
                    with st.form(f'edit{card["id"]}'):
                        q = st.text_area("Pertanyaan", card["question"])
                        a = st.text_area("Jawaban", card["answer"])
                        cat = st.text_input("Kategori", card["category"])
                        if st.form_submit_button("Simpan perubahan"):
                            if q.strip() and a.strip():
                                database.update_card(card["id"], q, a, cat or "Umum")
                                st.success("Kartu diperbarui.")
                                st.rerun()
                            else:
                                st.error("Pertanyaan dan jawaban wajib diisi.")
            with e2:
                if st.button("Hapus", key=f'del{card["id"]}'):
                    st.session_state[f'confirm{card["id"]}'] = True
                if st.session_state.get(f'confirm{card["id"]}'):
                    st.warning("Yakin ingin menghapus kartu ini?")
                    if st.button("Ya, hapus", key=f'yes{card["id"]}'):
                        database.delete_card(card["id"])
                        st.rerun()
                    if st.button("Batal", key=f'no{card["id"]}'):
                        st.session_state[f'confirm{card["id"]}'] = False
                        st.rerun()
    if not data:
        st.info("Belum ada kartu yang cocok.")

def study():
    st.title("🧠 Mulai Belajar")
    data = cards()
    if not data:
        st.info("Tambahkan kartu terlebih dahulu.")
        return
    ids = [x["id"] for x in data]
    if "study_ids" not in st.session_state or set(st.session_state.study_ids) != set(ids):
        st.session_state.study_ids = ids
        st.session_state.study_i = 0
        st.session_state.flipped = False
    current = {x["id"]:x for x in data}
    i = st.session_state.study_i
    card = current[st.session_state.study_ids[i]]
    st.progress((i+1)/len(data))
    st.caption(f'{card["category"]} • Kartu {i+1} dari {len(data)}')
    front = not st.session_state.flipped
    content = card["question"] if front else card["answer"]
    label = "PERTANYAAN" if front else "JAWABAN"
    st.markdown(f'<div class="flashcard"><p>{label}</p><h2>{content}</h2></div>', unsafe_allow_html=True)
    p,n,f,s = st.columns(4)
    if p.button("← Sebelumnya", use_container_width=True):
        st.session_state.study_i = (i-1)%len(data); st.session_state.flipped=False; st.rerun()
    if n.button("Balik kartu", type="primary", use_container_width=True):
        st.session_state.flipped = not st.session_state.flipped; st.rerun()
    if f.button("Berikutnya →", use_container_width=True):
        st.session_state.study_i = (i+1)%len(data); st.session_state.flipped=False; st.rerun()
    if s.button("🔀 Acak", use_container_width=True):
        random.shuffle(st.session_state.study_ids); st.session_state.study_i=0; st.session_state.flipped=False; st.rerun()
    if not front and st.button("Tandai sudah dipelajari"):
        database.log_study(card["id"], "dipelajari")
        st.success("Progres belajar dicatat.")

def quiz():
    st.title("✍️ Mode Kuis")
    data = cards()
    if len(data) < 2:
        st.info("Tambahkan minimal 2 kartu untuk memulai kuis.")
        return
    if st.button("Mulai / Ulangi Kuis", type="primary"):
        st.session_state.quiz_ids = [x["id"] for x in random.sample(data, len(data))]
        st.session_state.quiz_i = 0
        st.session_state.quiz_score = 0
        st.session_state.quiz_done = False
    if "quiz_ids" not in st.session_state:
        st.write("Kuis akan menggunakan semua kartu dalam urutan acak.")
        return
    if st.session_state.quiz_done:
        score = round(st.session_state.quiz_score/len(st.session_state.quiz_ids)*100)
        st.success(f'Selesai! Nilai {score}/100 — {st.session_state.quiz_score} benar dari {len(st.session_state.quiz_ids)} soal.')
        return
    i = st.session_state.quiz_i
    lookup = {x["id"]:x for x in data}
    if i >= len(st.session_state.quiz_ids):
        st.session_state.quiz_done=True; st.rerun()
    card = lookup.get(st.session_state.quiz_ids[i])
    if not card:
        st.warning("Kartu berubah. Mulai ulang kuis."); return
    st.progress((i+1)/len(st.session_state.quiz_ids))
    st.caption(f'Soal {i+1} dari {len(st.session_state.quiz_ids)} • {card["category"]}')
    st.subheader(card["question"])
    with st.form(f"quiz{i}"):
        answer = st.text_input("Jawaban kamu")
        if st.form_submit_button("Periksa Jawaban", type="primary"):
            if not answer.strip():
                st.warning("Masukkan jawaban.")
            else:
                correct = answer.strip().casefold() == card["answer"].strip().casefold()
                if correct:
                    st.session_state.quiz_score += 1
                    st.success("Benar!")
                    database.log_study(card["id"], "benar")
                else:
                    st.error(f'Belum tepat. Jawaban: {card["answer"]}')
                    database.log_study(card["id"], "salah")
                st.session_state.quiz_i += 1
                st.rerun()

if page == "Dashboard": dashboard()
elif page == "Tambah Kartu": add_card()
elif page == "Koleksi Kartu": collection()
elif page == "Mulai Belajar": study()
else: quiz()

st.sidebar.divider()
st.sidebar.caption("Dibuat dengan Python + Streamlit")
