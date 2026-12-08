from fastapi import FastAPI
from case_model import CaseCreate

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

@app.post("/cases")
def create_case(case: CaseCreate) -> dict[str, object]:
    return {"ok": True, "received": case.model_dump()}