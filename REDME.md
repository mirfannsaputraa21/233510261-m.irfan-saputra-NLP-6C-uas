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

# Arsitektur system
┌─────────────────────────────────────────────────────────────────────────────┐
│                              USER INPUT                                    │
│                        "apa arti taberu?"                                  │
└─────────────────────────────────────────────────────────────────────────────┘
                                      ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                    STREAMLIT UI (app.py)                                  │
│              Tampilkan input user dan loading state                        │
└─────────────────────────────────────────────────────────────────────────────┘
                                      ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                    LANGGRAPH - NODE 1: CLASSIFY_QUERY                      │
│  1. Deteksi kata kunci: "taberu"                                           │
│  2. Klasifikasi: KATA_KERJA                                                │
└─────────────────────────────────────────────────────────────────────────────┘
                                      ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                    LANGGRAPH - CONDITIONAL EDGE                            │
│  Routing berdasarkan klasifikasi:                                          │
│  KATA_TUNJUK → process_query (handle_kata_tunjuk)                         │
│  KATA_KERJA  → process_query (handle_kata_kerja)                          │
│  KATA_SIFAT  → process_query (handle_kata_sifat)                          │
│  UMUM        → process_query (handle_umum)                                │
└─────────────────────────────────────────────────────────────────────────────┘
                                      ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                    LANGGRAPH - NODE 2: PROCESS_QUERY                       │
│  1. Panggil fungsi sesuai klasifikasi                                      │
│  2. Fungsi akan:                                                           │
│     • Cari di RAG (database) dulu                                          │
│     • Jika ditemukan → langsung jawab                                     │
│     • Jika tidak ditemukan → tanya LLM                                    │
└─────────────────────────────────────────────────────────────────────────────┘
                                      ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                    RAG ENGINE (rag_engine.py)                              │
│  1. Database: minna_vocab.txt (800+ kosakata)                             │
│  2. Search & scoring logic                                                 │
│  3. Format response                                                        │
└─────────────────────────────────────────────────────────────────────────────┘
                                      ↓
┌─────────────────────────────────────────────────────────────────────────────┐
│                              RESPONSE                                      │
│  **Kata/Frasa:** 食べる                                                    │
│  **Baca:** たべる                                                          │
│  **Romaji:** taberu                                                       │
│  **Arti:** Makan                                                          │
└─────────────────────────────────────────────────────────────────────────────┘

# implementasikan langgraph
┌─────────────────────────────────────────────────────────────────────────────┐
│                         IMPLEMENTASI LANGGRAPH                            │
│                 Alur Kerja Berbasis State Management                       │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                        1. DEFINE STATE                                    │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐  │
│  │  class AgentState(TypedDict):                                       │  │
│  │      query: str        # Pertanyaan dari pengguna                   │  │
│  │      classification: str  # Hasil klasifikasi                      │  │
│  │      response: str     # Jawaban yang akan dikirim                 │  │
│  └─────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  ▶ Fungsi: Mendefinisikan data yang dibawa antar node                     │
│  ▶ Keunggulan: State terkelola dengan baik dan konsisten                  │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                        2. NODE 1: CLASSIFY_QUERY                          │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐  │
│  │  def classify_query(state: AgentState):                             │  │
│  │      query = state["query"].lower()                                 │  │
│  │                                                                      │  │
│  │      # Deteksi kata kunci                                            │  │
│  │      kata_kerja = ["taberu", "nomu", "iku", "kuru", "suru"]         │  │
│  │      kata_tunjuk = ["kono", "sono", "ano", "kore", "sore", "are"]   │  │
│  │      kata_sifat = ["ii", "warui", "ookii", "takai"]                 │  │
│  │                                                                      │  │
│  │      if any(word in query for word in kata_kerja):                  │  │
│  │          classification = "KATA_KERJA"                              │  │
│  │      elif any(word in query for word in kata_tunjuk):              │  │
│  │          classification = "KATA_TUNJUK"                             │  │
│  │      elif any(word in query for word in kata_sifat):               │  │
│  │          classification = "KATA_SIFAT"                              │  │
│  │      else:                                                           │  │
│  │          classification = "UMUM"                                    │  │
│  │                                                                      │  │
│  │      return {"classification": classification}                      │  │
│  └─────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  ▶ Fungsi: Mengklasifikasikan pertanyaan berdasarkan kata kunci            │
│  ▶ Output: classification (KATA_KERJA / KATA_TUNJUK / KATA_SIFAT / UMUM)  │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                        3. CONDITIONAL EDGE                                │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐  │
│  │  def route_query(state: AgentState) -> Literal["process_query", END]:│  │
│  │      if state.get("response"):                                      │  │
│  │          return END  # Sudah ada response, selesai                  │  │
│  │      else:                                                           │  │
│  │          return "process_query"  # Lanjut ke proses                 │  │
│  └─────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  ▶ Fungsi: Menentukan node selanjutnya berdasarkan kondisi                 │
│  ▶ Output: "process_query" atau END                                        │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                        4. ROUTING BERDASARKAN KLASIFIKASI                  │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐  │
│  │  workflow.add_conditional_edges(                                    │  │
│  │      "classify_query",                                              │  │
│  │      route_query,                                                   │  │
│  │      {                                                              │  │
│  │          "process_query": "process_query",  # Lanjut ke proses     │  │
│  │          END: END                    # Selesai                     │  │
│  │      }                                                               │  │
│  │  )                                                                   │  │
│  └─────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  ▶ Fungsi: Percabangan berdasarkan klasifikasi                            │
│  ▶ Keunggulan: Alur dinamis sesuai jenis pertanyaan                       │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                        5. NODE 2: PROCESS_QUERY                           │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐  │
│  │  def process_query(state: AgentState):                              │  │
│  │      query = state["query"]                                         │  │
│  │      classification = state["classification"]                       │  │
│  │                                                                      │  │
│  │      if classification == "KATA_KERJA":                             │  │
│  │          response = handle_kata_kerja(query)                       │  │
│  │      elif classification == "KATA_TUNJUK":                         │  │
│  │          response = handle_kata_tunjuk(query)                      │  │
│  │      elif classification == "KATA_SIFAT":                          │  │
│  │          response = handle_kata_sifat(query)                       │  │
│  │      else:                                                           │  │
│  │          response = handle_umum(query)                             │  │
│  │                                                                      │  │
│  │      return {"response": response}                                  │  │
│  └─────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  ▶ Fungsi: Memproses query sesuai klasifikasi dan menghasilkan response    │
│  ▶ Output: response (jawaban untuk pengguna)                              │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                        6. BUILD GRAPH                                     │
│                                                                             │
│  ┌─────────────────────────────────────────────────────────────────────┐  │
│  │  workflow = StateGraph(AgentState)                                  │  │
│  │                                                                      │  │
│  │  # Tambahkan node                                                   │  │
│  │  workflow.add_node("classify_query", classify_query)                │  │
│  │  workflow.add_node("process_query", process_query)                  │  │
│  │                                                                      │  │
│  │  # Set entry point                                                  │  │
│  │  workflow.set_entry_point("classify_query")                         │  │
│  │                                                                      │  │
│  │  # Tambahkan edge dari process ke END                              │  │
│  │  workflow.add_edge("process_query", END)                            │  │
│  │                                                                      │  │
│  │  # Compile graph                                                    │  │
│  │  app = workflow.compile()                                           │  │
│  └─────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  ▶ Fungsi: Membangun dan mengkompilasi graph                              │
│  ▶ Output: Aplikasi LangGraph yang siap digunakan                         │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                        7. VISUALISASI ALUR KERJA                         │
│                                                                             │
│                    ┌─────────────────────────────┐                        │
│                    │          START              │                        │
│                    └─────────────────────────────┘                        │
│                                  │                                        │
│                                  ▼                                        │
│                    ┌─────────────────────────────┐                        │
│                    │   NODE 1: CLASSIFY_QUERY    │                        │
│                    │   Deteksi kata kunci dan     │                        │
│                    │   klasifikasi                │                        │
│                    └─────────────────────────────┘                        │
│                                  │                                        │
│                                  ▼                                        │
│                    ┌─────────────────────────────┐                        │
│                    │   CONDITIONAL EDGE          │                        │
│                    │   Routing berdasarkan       │                        │
│                    │   klasifikasi               │                        │
│                    └─────────────────────────────┘                        │
│                                  │                                        │
│          ┌───────────────────────┼───────────────────────┐                │
│          │                       │                       │                │
│          ▼                       ▼                       ▼                │
│┌─────────────────┐   ┌─────────────────┐   ┌─────────────────┐          │
││ KATA_TUNJUK     │   │ KATA_KERJA      │   │ KATA_SIFAT      │          │
││ handle_kata_    │   │ handle_kata_    │   │ handle_kata_    │          │
││ tunjuk()        │   │ kerja()         │   │ sifat()         │          │
│└─────────────────┘   └─────────────────┘   └─────────────────┘          │
│          │                       │                       │                │
│          └───────────────────────┼───────────────────────┘                │
│                                  │                                        │
│                                  ▼                                        │
│                    ┌─────────────────────────────┐                        │
│                    │   NODE 2: PROCESS_QUERY     │                        │
│                    │   Panggil handler sesuai    │                        │
│                    │   klasifikasi               │                        │
│                    └─────────────────────────────┘                        │
│                                  │                                        │
│                                  ▼                                        │
│                    ┌─────────────────────────────┐                        │
│                    │            END              │                        │
│                    └─────────────────────────────┘                        │
└─────────────────────────────────────────────────────────────────────────────┘

# Implementasi LangSmith - Asisten Kosakata Bahasa Jepang
📡 Apa itu LangSmith?
LangSmith adalah platform observability untuk aplikasi LLM yang dikembangkan oleh LangChain. Platform ini memungkinkan pengembang untuk melakukan tracing, monitoring, debugging, dan evaluasi performa model secara real-time.

Dalam proyek ini, LangSmith digunakan untuk memastikan transparansi dan keandalan sistem kecerdasan buatan.

## 📸 Screenshot

### 1. Tampilan Chatbot
![tampilan utama ](gambar/tampilan_utama.png)

### 2. Keterangan Informasi
![Keterangan Informasi ](gambar/keterangan_informasi.png)


### 3. cara kerja dan library
![cara kerja dan library](gambar/cara_kerja_dan_Library.png)


### 4. contoh pertanyaan 
![contoh_pertanyaan_dan_reset_chat ](gambar/contoh_pertanyaan_dan_reset_chat.png)

### 5. contoh pertanyaan 
![contoh_pertanyaan_dan_reset_chat ](gambar/contoh_pertanyaan_dan_reset_chat.png)

### 6. implementasi pertanyaan seputar kosa kata
![struktur_code ](gambar/pertanyaan_seputar_kosa_kata_dan_penjelasannya.png)



## 🚀 Cara Menjalankan

### 1. Install Dependencies
```bash
pip install -r requirements.txt

