"""Synthetic-only retrieval. Never resolve private index paths here."""
import hashlib
import json
from pathlib import Path

import faiss
from sentence_transformers import SentenceTransformer

MODEL = "sentence-transformers/all-MiniLM-L6-v2"
REVISION = "1110a243fdf4706b3f48f1d95db1a4f5529b4d41"
DATA = Path(__file__).resolve().parents[1] / "data/sample/passages.jsonl"
THRESHOLD = 0.50
REFUSAL = "I couldn't find that in the sample material."


class Sample:
    def __init__(self):
        raw = DATA.read_bytes()
        self.rows = [json.loads(line) for line in raw.splitlines()]
        if not all(r["synthetic"] is True for r in self.rows):
            raise ValueError("Expected synthetic records")
        self.model = SentenceTransformer(MODEL, revision=REVISION, device="cpu")
        texts = [r["question"] + " " + r["answer"] for r in self.rows]
        vectors = self.model.encode(texts, normalize_embeddings=True)
        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)
        self.version = hashlib.sha256(raw + REVISION.encode() + b"flat-ip-v1").hexdigest()[:12]

    def search(self, question):
        vector = self.model.encode([question], normalize_embeddings=True)
        scores, ids = self.index.search(vector, 5)
        return [(self.rows[i], float(s)) for i, s in zip(ids[0], scores[0]) if i >= 0]


def answer(hits):
    if not hits or hits[0][1] < THRESHOLD:
        return REFUSAL
    return hits[0][0]["answer"]


def render(st, reserve, now):
    st.set_page_config(page_title="The Christian Project")
    st.title("The Christian Project")
    st.caption("Synthetic Q&A · Local retrieval · No OpenAI calls")
    sample = st.cache_resource(Sample)()
    question = st.chat_input("Try: Can I pray without words?", max_chars=2000)
    if question and question.strip():
        warning = reserve(st.session_state, now)
        if warning:
            st.warning(warning)
            return
        hits = sample.search(question)
        st.chat_message("user").write(question)
        result = answer(hits)
        st.chat_message("assistant").write(result)
        if result != REFUSAL:
            st.caption("Quoted from synthetic passage " + hits[0][0]["id"])
        with st.expander("Closest passages and cosine scores"):
            for row, score in hits:
                st.write(f"{row['id']} ({score:.3f}) — {row['question']} {row['answer']}")
