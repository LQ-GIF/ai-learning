from fastapi import FastAPI
from case_model import CaseCreate

app = FastAPI(title="建筑案例 API")

CASES: list[dict[str, object]] = []

@app.get("/health")
def health() -> dict[str, bool]:
    return {"ok": True}

@app.post("/cases")
def create_case(case: CaseCreate) -> dict[str, object]:
    record = case.model_dump()
    record["id"] = len(CASES) + 1
    CASES.append(record)
    return record

@app.get("/cases")
def list_cases(
    city: str | None = None,
    case_type: str | None = None,
    min_area: int | None = None,
) -> list[dict[str, object]]:
    result: list[dict[str, object]] = []
    for case in CASES:
        if city is not None and case["location"] != city:
            continue
        if case_type is not None and case["case_type"] != case_type:
            continue
        if min_area is not None:
            area = case["area"]
            if not isinstance(area, int) or area < min_area:
                continue
        result.append(case)
    return result

@app.get("/cases/{case_id}")
def get_case(case_id: int) -> dict[str, object]:
    for case in CASES:
        if case["id"] == case_id:
            return case
    return {"error": "没有这条案例"}