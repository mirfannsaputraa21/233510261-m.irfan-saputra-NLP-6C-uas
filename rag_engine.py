# rag_engine.py
import re

class JapaneseVocabRAG:
    def __init__(self, txt_path: str):
        self.vocabulary = []
        self.txt_path = txt_path
        self._load_from_txt(txt_path)
        print(f"📊 RAG: Memuat {len(self.vocabulary)} kosakata dari {txt_path}")
    
    def _load_from_txt(self, txt_path: str):
        try:
            with open(txt_path, "r", encoding="utf-8") as f:
                content = f.read()
            
            lines = content.split('\n')
            current_lesson = ""
            i = 0
            
            while i < len(lines):
                line = lines[i].strip()
                
                if "第" in line and "課" in line:
                    current_lesson = line
                    i += 1
                    continue
                
                if "No Kosakata Romaji Arti" in line or "No Kosakata Kanji Arti" in line:
                    i += 1
                    continue
                
                if not line:
                    i += 1
                    continue
                
                parts = re.split(r'\t+|\s{2,}', line)
                parts = [p.strip() for p in parts if p.strip()]
                
                if parts and parts[0].isdigit():
                    vocab = {
                        'no': parts[0],
                        'kana': parts[1] if len(parts) > 1 else '',
                        'romaji': parts[2] if len(parts) > 2 else '',
                        'meaning': parts[3] if len(parts) > 3 else '',
                        'lesson': current_lesson
                    }
                    if ' ' in vocab['kana']:
                        kana_parts = vocab['kana'].split(' ')
                        if len(kana_parts) >= 2:
                            vocab['kanji'] = kana_parts[1]
                            vocab['kana'] = kana_parts[0]
                    self.vocabulary.append(vocab)
                
                elif len(parts) >= 3:
                    vocab = {
                        'no': '',
                        'kana': parts[0],
                        'romaji': parts[1] if len(parts) > 1 else '',
                        'meaning': parts[2] if len(parts) > 2 else '',
                        'lesson': current_lesson
                    }
                    if ' ' in vocab['kana']:
                        kana_parts = vocab['kana'].split(' ')
                        if len(kana_parts) >= 2:
                            vocab['kanji'] = kana_parts[1]
                            vocab['kana'] = kana_parts[0]
                    self.vocabulary.append(vocab)
                
                i += 1
                
        except FileNotFoundError:
            print(f"❌ File tidak ditemukan: {txt_path}")
        except Exception as e:
            print(f"❌ Gagal load TXT: {e}")
    
    def search(self, query: str) -> dict:
        query_lower = query.lower()
        stopwords = ["apa", "bahasa", "jepang", "nya", "arti", "kata", "dari", "adalah", "itu", "ini"]
        for word in stopwords:
            query_lower = query_lower.replace(word, "")
        query_lower = query_lower.strip()
        
        if not query_lower:
            query_lower = query.lower().split()[0] if query.lower().split() else ""
        
        best_match = None
        best_score = 0
        
        for vocab in self.vocabulary:
            score = 0
            
            if 'meaning' in vocab and vocab['meaning']:
                if query_lower in vocab['meaning'].lower():
                    score += 10
                elif vocab['meaning'].lower() in query_lower:
                    score += 8
            
            if 'kana' in vocab and vocab['kana']:
                if query_lower in vocab['kana'].lower():
                    score += 7
            
            if 'kanji' in vocab and vocab['kanji']:
                if query_lower in vocab['kanji'].lower():
                    score += 7
            
            if 'romaji' in vocab and vocab['romaji']:
                if query_lower in vocab['romaji'].lower():
                    score += 7
            
            if score > best_score:
                best_score = score
                best_match = vocab
        
        return best_match if best_score > 0 else None
    
    def format_response(self, vocab: dict) -> str:
        if not vocab:
            return None
        
        kanji = vocab.get('kanji', '')
        kana = vocab.get('kana', '')
        romaji = vocab.get('romaji', '')
        meaning = vocab.get('meaning', '')
        lesson = vocab.get('lesson', '')
        no = vocab.get('no', '')
        
        main_word = kanji if kanji else kana
        
        response = f"**Kata/Frasa:** {main_word}\n"
        if kanji and kana and kanji != kana:
            response += f"**Baca (Kana):** {kana}\n"
        elif kana:
            response += f"**Baca (Kana):** {kana}\n"
        if romaji:
            response += f"**Romaji:** {romaji}\n"
        if meaning:
            response += f"**Arti:** {meaning}\n"
        if lesson:
            response += f"\n_📖 Sumber: {lesson}"
        if no:
            response += f" (No. {no})_"
        
        return response