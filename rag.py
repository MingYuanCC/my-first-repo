import json
import math
import re
from pathlib import Path

import jieba

DOC_DIR = Path("docs")
INDEX_FILE = Path("index.json")
CHUNK_SIZE = 350


def load_docs():
    docs = []
    for p in sorted(DOC_DIR.glob("**/*")):
        if p.suffix.lower() in {".txt", ".md"}:
            docs.append((p.name, p.read_text(encoding="utf-8", errors="ignore")))
    return docs


def split_chunks(text):
    paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    chunks, buf = [], ""
    for p in paras:
        if len(buf) + len(p) <= CHUNK_SIZE:
            buf = f"{buf}\n{p}".strip()
            continue
        if buf:
            chunks.append(buf)
        while len(p) > CHUNK_SIZE:
            chunks.append(p[:CHUNK_SIZE])
            p = p[CHUNK_SIZE:]
        buf = p
    if buf:
        chunks.append(buf)
    return chunks


def tokenize(text):
    return [w for w in jieba.lcut_for_search(text.lower()) if len(w.strip()) > 1]


def build_index():
    chunks = []
    for name, text in load_docs():
        for i, c in enumerate(split_chunks(text)):
            chunks.append({
                "id": f"{name}#{i}",
                "source": name,
                "text": c,
                "terms": tokenize(c),
            })

    df = {}
    for c in chunks:
        for t in set(c["terms"]):
            df[t] = df.get(t, 0) + 1

    n = max(len(chunks), 1)
    idf = {t: math.log((n + 1) / (v + 1)) + 1 for t, v in df.items()}

    INDEX_FILE.write_text(
        json.dumps({"chunks": chunks, "idf": idf}, ensure_ascii=False),
        encoding="utf-8",
    )
    return len(chunks)


def load_index():
    if not INDEX_FILE.exists():
        build_index()
    return json.loads(INDEX_FILE.read_text(encoding="utf-8"))


def search(query, top_k=3):
    idx = load_index()
    q = [t for t in tokenize(query) if t in idx["idf"]]
    hits = []
    for c in idx["chunks"]:
        terms = set(c["terms"])
        score = sum(idx["idf"][t] for t in q if t in terms)
        if score > 0:
            hits.append((score, c))
    hits.sort(key=lambda x: x[0], reverse=True)
    return [
        {"score": round(s, 2), "source": c["source"], "text": c["text"]}
        for s, c in hits[:top_k]
    ]
