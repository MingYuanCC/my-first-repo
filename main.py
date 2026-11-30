from fastapi import FastAPI
from fastapi.responses import FileResponse

app = FastAPI()

@app.get("/")
def index():
    return FileResponse("static/index.html")

@app.get("/api")
def api():
    return {"message": "Hello World"}
