import streamlit as st
import pandas as pd
import random
from database import *
st.set_page_config(page_title="Smart Flash Card",page_icon="✦",layout="wide")
init_db()
if "dark" not in st.session_state: st.session_state.dark=False
def css(d):
    bg,panel,fg,muted,border=("#111315","#1b1f22","#f4f4f1","#a6ada9","#30383a") if d else ("#f7f7f4","#fff","#242824","#747b73","#e5e8e1")
    st.markdown(f"""<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');
    html,body,[class*="css"]{{font-family:'DM Sans',sans-serif}}
    .stApp{{background:{bg};color:{fg}}}
    [data-testid="stSidebar"]{{background:{panel};border-right:1px solid {border}}}
    [data-testid="stMetric"]{{background:{panel};padding:18px;border:1px solid {border};border-radius:14px}}
    .head{{font-size:2rem;font-weight:700;letter-spacing:-1px}}
    .muted{{color:{muted}}}
    .flash{{background:{panel};border:1px solid {border};border-radius:22px;padding:48px 25px;min-height:220px;text-align:center;animation:appear .35s ease}}
    .panel{{background:{panel};border:1px solid {border};border-radius:18px;padding:22px}}
    @keyframes appear{{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:translateY(0)}}}}
    div.stButton>button{{border-radius:10px;min-height:42px;font-weight:600}}
    </style>""",unsafe_allow_html=True)
css(st.session_state.dark)
if "user" not in st.session_state:
    _,c,_=st.columns([1,1.2,1])
    with c:
        st.markdown("<div class='head'>✦ Smart Flash Card</div><p class='muted'>Ruang belajar sederhana untuk mengingat lebih banyak.</p>",unsafe_allow_html=True)
        t1,t2=st.tabs(["Masuk","Daftar"])
        with t1:
            with st.form("login"):
                u=st.text_input("Username"); p=st.text_input("Password",type="password")
                go=st.form_submit_button("Masuk",use_container_width=True)
            if go:
                user=verify_user(u.strip(),p)
                if user: st.session_state.user=user; st.rerun()
                else: st.error("Username atau password salah.")
        with t2:
            with st.form("register"):
                u=st.text_input("Buat username"); p=st.text_input("Buat password",type="password"); p2=st.text_input("Ulangi password",type="password")
                go=st.form_submit_button("Buat akun",use_container_width=True)
            if go:
                if len(u.strip())<3: st.warning("Username minimal 3 karakter.")
                elif len(p)<8: st.warning("Password minimal 8 karakter.")
                elif p!=p2: st.warning("Konfirmasi password tidak sama.")
                elif create_user(u.strip(),p): st.success("Akun dibuat. Silakan masuk.")
                else: st.error("Username sudah digunakan.")
    st.stop()
uid=st.session_state.user["id"]
with st.sidebar:
    st.markdown("## ✦ Smart Flash Card")
    st.caption("Belajar sebagai **"+st.session_state.user["username"]+"**")
    page=st.radio("MENU",["Dashboard","Koleksi Kartu","Mode Belajar","Kuis"])
    st.divider()
    st.session_state.dark=st.toggle("Mode gelap",value=st.session_state.dark)
    if st.button("Keluar",use_container_width=True):
        del st.session_state["user"]; st.rerun()
css(st.session_state.dark)
cards=get_cards(uid)
if page=="Dashboard":
    st.markdown("<div class='head'>Dashboard</div><p class='muted'>Ringkasan aktivitas belajarmu.</p>",unsafe_allow_html=True)
    prog=get_progress(uid,7)
    a,b,c=st.columns(3); a.metric("Total kartu",len(cards)); b.metric("Sesi belajar (7 hari)",sum(x["total"] for x in prog)); c.metric("Hari aktif",sum(x["total"]>0 for x in prog))
    st.subheader("Aktivitas belajar")
    df=pd.DataFrame(prog); df["Tanggal"]=pd.to_datetime(df["day"]); df=df.set_index("Tanggal")[["total"]].rename(columns={"total":"Kartu dipelajari"})
    st.line_chart(df,use_container_width=True)
    st.subheader("Mulai belajar")
    with st.expander("＋ Tambah kartu cepat"):
        with st.form("quick"):
            q=st.text_input("Pertanyaan"); ans=st.text_area("Jawaban")
            if st.form_submit_button("Simpan"):
                if q.strip() and ans.strip(): add_card(uid,q.strip(),ans.strip()); st.rerun()
                else: st.warning("Lengkapi pertanyaan dan jawaban.")
elif page=="Koleksi Kartu":
    st.markdown("<div class='head'>Koleksi kartu</div>",unsafe_allow_html=True)
    search=st.text_input("Cari kartu")
    with st.expander("＋ Tambah kartu baru"):
        with st.form("add"):
            q=st.text_input("Pertanyaan"); ans=st.text_area("Jawaban")
            if st.form_submit_button("Simpan"):
                if q.strip() and ans.strip(): add_card(uid,q.strip(),ans.strip()); st.rerun()
                else: st.warning("Isi semua bagian.")
    for card in cards:
        if search.lower() in (card["question"]+" "+card["answer"]).lower():
            with st.expander(card["question"]):
                st.write(card["answer"])
                with st.form(f"edit{card['id']}"):
                    q=st.text_input("Pertanyaan",card["question"]); ans=st.text_area("Jawaban",card["answer"])
                    x,y=st.columns(2)
                    if x.form_submit_button("Simpan perubahan"): update_card(uid,card["id"],q.strip(),ans.strip()); st.rerun()
                    if y.form_submit_button("Hapus"): delete_card(uid,card["id"]); st.rerun()
elif page=="Mode Belajar":
    st.markdown("<div class='head'>Mode belajar</div>",unsafe_allow_html=True)
    if not cards: st.info("Tambahkan kartu terlebih dahulu.")
    else:
        if "idx" not in st.session_state: st.session_state.idx=0
        if "flip" not in st.session_state: st.session_state.flip=False
        idx=st.session_state.idx%len(cards); card=cards[idx]
        label="JAWABAN" if st.session_state.flip else "PERTANYAAN"
        content=card["answer"] if st.session_state.flip else card["question"]
        st.caption(f"KARTU {idx+1:02d} / {len(cards):02d}")
        st.markdown(f"<div class='flash'><div class='muted'>{label}</div><h2 style='margin-top:30px'>{content}</h2></div>",unsafe_allow_html=True)
        x,y,z=st.columns(3)
        if x.button("← Sebelumnya",use_container_width=True): st.session_state.idx=(idx-1)%len(cards); st.session_state.flip=False; st.rerun()
        if y.button("Balik kartu",use_container_width=True): st.session_state.flip=not st.session_state.flip; st.rerun()
        if z.button("Berikutnya →",use_container_width=True): st.session_state.idx=(idx+1)%len(cards); st.session_state.flip=False; st.rerun()
        if st.session_state.flip and st.button("✓ Tandai sudah dipelajari",use_container_width=True):
            record_study(uid,card["id"]); st.success("Aktivitas dicatat."); st.session_state.idx=(idx+1)%len(cards); st.session_state.flip=False; st.rerun()
else:
    st.markdown("<div class='head'>Kuis</div>",unsafe_allow_html=True)
    if not cards: st.info("Tambahkan kartu terlebih dahulu.")
    else:
        if "quizid" not in st.session_state: st.session_state.quizid=random.choice(cards)["id"]
        if st.button("Soal berikutnya"): st.session_state.quizid=random.choice(cards)["id"]; st.session_state.pop("reveal",None); st.rerun()
        card=next((x for x in cards if x["id"]==st.session_state.quizid),cards[0])
        st.markdown(f"<div class='panel'><div class='muted'>PERTANYAAN</div><h2>{card['question']}</h2></div>",unsafe_allow_html=True)
        if st.button("Lihat jawaban"): st.session_state.reveal=True
        if st.session_state.get("reveal"):
            st.success(card["answer"])
            if st.button("Catat sudah dipelajari"): record_study(uid,card["id"]); st.rerun()
