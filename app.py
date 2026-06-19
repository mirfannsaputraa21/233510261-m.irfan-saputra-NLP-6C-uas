# app.py
import streamlit as st
from main_agent import app
import sys
import traceback
# Konfigurasi halaman Streamlit
st.set_page_config(
    page_title="Asisten Kosakata Bahasa Jepang",
    page_icon="🇯🇵",
    layout="wide"
)
# =========================

# Judul aplikasi
st.title("🇯🇵 Asisten Kosakata Bahasa Jepang")
st.markdown("""
    Sistem berbasis **RAG + Qwen2.5-7B (Cloud)** untuk membantu belajar kosakata bahasa Jepang.
    
    **Teknologi:** LangChain | LangGraph | LangSmith | Qwen2.5-7B (HF Inference API) | RAG
""")
# session_state untuk menyimpan status percakapan
# ===== INISIALISASI =====
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "こんにちは！ Tanyakan kata atau frasa bahasa Jepang yang ingin Anda pelajari!"}
    ]

# ===== SIDEBAR =====
with st.sidebar:
    st.header("📊 Informasi")
    st.markdown("""
    **Klasifikasi:**
    - 🔵 **KATA_TUNJUK**: kono, sono, ano, kore, sore, are
    - 🟢 **KATA_KERJA**: taberu, nomu, iku, kuru, suru
    - 🟡 **KATA_SIFAT**: ii, warui, ookii, takai
    - 💬 **UMUM**: Pertanyaan lainnya
    
    **Cara Kerja:**
    1. ✅ Cari di database RAG (Minna no Nihongo)
    2. ✅ Jika tidak ada, gunakan Qwen2.5-7B (Cloud)
    
    **Library:**
    - ✅ LangChain (Orkestrasi)
    - ✅ LangGraph (Alur Kerja)
    - ✅ LangSmith (Monitoring)
    - ✅ RAG (Database Kosakata)
    """)
    
    st.divider()
    
    st.subheader("💡 Contoh Pertanyaan")
    contoh = [
        "apa arti taberu?",
        "bahasa jepangnya minum",
        "selamat pagi dalam bahasa Jepang",
        "apa bedanya kono dan sono?",
        "terima kasih dalam bahasa Jepang",
        "apa itu bahasa Jepang?"
    ]
    for q in contoh:
        if st.button(q, key=q, use_container_width=True):
            st.session_state.prompt_example = q
            st.rerun()
    
    st.divider()
    
    if st.button("🧹 Reset Chat", use_container_width=True):
        st.session_state.messages = [
            {"role": "assistant", "content": "こんにちは！ Tanyakan kata atau frasa bahasa Jepang yang ingin Anda pelajari!"}
        ]
        st.rerun()

# ===== TAMPILKAN CHAT =====
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ===== INPUT =====
prompt = st.chat_input("Tanyakan kata atau frasa bahasa Jepang...")

if hasattr(st.session_state, 'prompt_example') and st.session_state.prompt_example:
    prompt = st.session_state.prompt_example
    st.session_state.prompt_example = None

if prompt:
    with st.chat_message("user"):
        st.markdown(prompt)
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    with st.chat_message("assistant"):
        with st.spinner("🔍 Mencari di database..."):
            try:
        # Mengirim ke LangGraph untuk klasifikasi dan pemrosesan 
                result = app.invoke({"query": prompt})
                response = result["response"]
                classification = result["classification"]
                
                if classification == "KATA_TUNJUK":
                    st.info(f"🔵 Diklasifikasikan: **KATA_TUNJUK**")
                elif classification == "KATA_KERJA":
                    st.success(f"🟢 Diklasifikasikan: **KATA_KERJA**")
                elif classification == "KATA_SIFAT":
                    st.warning(f"🟡 Diklasifikasikan: **KATA_SIFAT**")
                else:
                    st.info(f"💬 Diklasifikasikan: **UMUM**")
                
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
                
            except Exception as e:
                st.error(f"❌ Error: {e}")
                st.code(traceback.format_exc())

st.divider()
st.caption("🚀 UAS NLP - Asisten Kosakata Jepang | LangChain + LangGraph + LangSmith + RAG + Qwen2.5-7B")