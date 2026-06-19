# UAS NLP - Asisten Kosakata Bahasa Jepang

## 📋 Deskripsi Proyek
Sistem chatbot berbasis NLP/LLM untuk membantu belajar kosakata bahasa Jepang dari buku Minna no Nihongo menggunakan RAG (Retrieval-Augmented Generation) dan LLM Qwen2.5-7B.

## 🔧 Teknologi
- **LLM**: Qwen2.5-7B-Instruct (Hugging Face Inference API)
- **Library**: LangChain, LangGraph, LangSmith
- **RAG**: Database Kosakata Minna no Nihongo (800+ kata)
- **Frontend**: Streamlit
- **Bahasa**: Python 3.10+

## 📊 Alur Kerja
1. User memasukkan query (pertanyaan tentang kosakata Jepang)
2. Sistem klasifikasi (KATA_TUNJUK / KATA_KERJA / KATA_SIFAT / UMUM)
3. Sistem mencari di database RAG (minna_vocab.txt)
4. Jika ditemukan → jawab dari database
5. Jika tidak ditemukan → tanya LLM Qwen2.5-7B
6. Sistem berikan respons lengkap (Kanji, Kana, Romaji, Arti)

## 🚀 Cara Menjalankan

### 1. Install Dependencies
```bash
pip install -r requirements.txt