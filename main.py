from fastapi import FastAPI
from fastapi.responses import FileResponse

app = FastAPI()

@app.get("/")
def index():
    return FileResponse("static/index.html")

@app.get("/api")
def api():
    return {"message": "Hello World"}

from pathlib import Path

import rag
from fastapi import File, UploadFile
from pydantic import BaseModel

class AskBody(BaseModel):
    question: str

@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    Path("docs").mkdir(exist_ok=True)
    name = Path(file.filename or "untitled.txt").name
    (Path("docs") / name).write_bytes(await file.read())
    return {"file": name, "chunks": rag.build_index()}

@app.post("/search")
def search(body: AskBody):
    return {"hits": rag.search(body.question)}

import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com",
)

@app.post("/ask")
def ask(body: AskBody):
    hits = rag.search(body.question)
    if not hits:
        return {"answer": "资料里没有找不到相关内容。", "sources": []}

    context = "\n\n".join(f"[{h['source']}] {h['text']}" for h in hits)

    r = client.chat.completions.create(
        model="deepseek-chat",
        messages=[
            {
                "role": "system",
                "content": "只根据资料回答。资料里没有的内容，直接说不知道，不要编。",
            },
            {
                "role": "user",
                "content": f"资料:\n{context}\n\n问题:{body.question}",
            },
        ],
        temperature=0,
    )
    return {
        "answer": r.choices[0].message.content,
        "sources": [h["source"] for h in hits],
    }
