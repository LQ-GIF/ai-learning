from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
def health() -> dict[str, bool]:
    return {"ok": True}

@app.get("/about")
def about() -> dict[str, str | int]:
    return {"name": "李泉", "learning": "FastAPI", "day": 1}

@app.get("/say-hi")
def say_hi() -> str:
    return "Hello, AI World"