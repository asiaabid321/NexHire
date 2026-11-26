from fastapi import FastAPI

app = FastAPI(title="Agent RH")

@app.get("/health")
def health():
    return {"status": "ok"}