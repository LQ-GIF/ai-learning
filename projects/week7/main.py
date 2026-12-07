from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
def health() -> dict:
    return {"ok": True}

@app.get("/about")
def about() -> dict:
    return {"name": "李泉", "learning": "FastAPI", "day": 1}

@app.get("/say_hi")
def say_hi() -> str:
    return "Hello, AI World"