# llm_services.py
# ============================================================
# FILE INI: HF Inference API + RAG untuk Kosakata Jepang
# ============================================================

from huggingface_hub import InferenceClient
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_huggingface import HuggingFaceEndpoint
from dotenv import load_dotenv
import os
from rag_engine import JapaneseVocabRAG

load_dotenv(override=True)

# ===== 1. Setup HF Inference API =====
HF_TOKEN = os.getenv("HUGGINGFACEHUB_API_TOKEN")



# Gunakan model 7B
MODEL_NAME = "Qwen/Qwen2.5-7B-Instruct"

print(f"📥 Menghubungkan ke model {MODEL_NAME} via HF Inference API...")

client = InferenceClient(api_key=HF_TOKEN)

# Test koneksi
try:
    test = client.chat_completion(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": "Halo"}],
        max_tokens=10
    )
    print(f"✅ Model {MODEL_NAME} berhasil terhubung!")
except Exception as e:
    print(f"❌ Error koneksi: {e}")
    client = None

print("✅ HF Inference API siap digunakan!\n")

# ===== 2. Inisialisasi RAG Engine =====
print("📚 Memuat database kosakata...")
rag = JapaneseVocabRAG(txt_path="minna_vocab.txt")
print("✅ RAG Engine siap!\n")

# ===== 3. Fungsi Pemrosesan =====

def call_hf_model(prompt: str, system_prompt: str = "Anda adalah asisten bahasa Jepang yang membantu.") -> str:
    """Memanggil HF Inference API dengan Qwen"""
    if not client:
        return "❌ Model tidak terhubung. Periksa token Anda."
    
    try:
        response = client.chat_completion(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt}
            ],
            max_tokens=300,
            temperature=0.5,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"❌ Error: {str(e)}"

def handle_kata_tunjuk(query: str) -> str:
    """Menjelaskan kata tunjuk"""
    result = rag.search(query)
    if result:
        return rag.format_response(result)
    
    prompt = f"""Jelaskan kata tunjuk bahasa Jepang berikut dengan singkat dan jelas dalam bahasa Indonesia:

Pertanyaan: {query}

Berikan penjelasan yang mencakup:
1. Jenis kata tunjuk
2. Contoh penggunaan
3. Perbedaan dengan kata tunjuk lain jika ada"""
    
    return call_hf_model(prompt, "Anda adalah guru bahasa Jepang yang ahli.")

def handle_kata_kerja(query: str) -> str:
    """Menjelaskan kata kerja"""
    result = rag.search(query)
    if result:
        return rag.format_response(result)
    
    prompt = f"""Jelaskan kata kerja bahasa Jepang berikut dengan singkat dan jelas dalam bahasa Indonesia:

Pertanyaan: {query}

Berikan penjelasan yang mencakup:
1. Arti kata kerja
2. Bentuk dasar dan bentuk lainnya
3. Contoh kalimat"""
    
    return call_hf_model(prompt, "Anda adalah guru bahasa Jepang yang ahli.")

def handle_kata_sifat(query: str) -> str:
    """Menjelaskan kata sifat"""
    result = rag.search(query)
    if result:
        return rag.format_response(result)
    
    prompt = f"""Jelaskan kata sifat bahasa Jepang berikut dengan singkat dan jelas dalam bahasa Indonesia:

Pertanyaan: {query}

Berikan penjelasan yang mencakup:
1. Arti kata sifat
2. Jenis kata sifat (i-adjective atau na-adjective)
3. Contoh penggunaan"""
    
    return call_hf_model(prompt, "Anda adalah guru bahasa Jepang yang ahli.")

def handle_umum(query: str) -> str:
    """Menjawab pertanyaan umum dengan RAG + HF Inference API"""
    # Cari di RAG dulu
    result = rag.search(query)
    if result:
        return rag.format_response(result)
    
    # Coba cari di RAG berdasarkan kata kunci
    for key in ["minum", "makan", "selamat pagi", "terima kasih"]:
        if key in query.lower():
            result = rag.search(key)
            if result:
                return rag.format_response(result)
    
    # Fallback ke HF Inference API
    prompt = f"""Jawab pertanyaan tentang bahasa Jepang berikut dengan jelas dan informatif dalam bahasa Indonesia:

Pertanyaan: {query}

Berikan jawaban yang bermanfaat untuk pelajar bahasa Jepang."""
    
    return call_hf_model(prompt, "Anda adalah guru bahasa Jepang yang ramah dan membantu.")