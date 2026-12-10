from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from case_model import CaseCreate
from pydantic import BaseModel

app = FastAPI(title="建筑案例 API v2")
CASES: list[dict[str, object]] = []

class CaseOut(BaseModel):
    id: int
    name: str
    location: str
    case_type: str
    area: int | None = None

class CaseNotFoundError(Exception):
    def __init__(self, case_id: int) -> None:
        self.case_id = case_id

@app.post("/cases", status_code=status.HTTP_201_CREATED, response_model=CaseOut)
def create_case(case: CaseCreate) -> dict[str, object]:
    record = case.model_dump()
    record["id"] = len(CASES) + 1
    record["internal_note"] = "仅内部可见"
    CASES.append(record)
    return record

@app.get("/cases", response_model=list[CaseOut])
def list_cases(
    city: str | None = None,
    case_type: str | None = None,
    min_area: int | None = None,
) -> list[dict[str, object]]:
    result: list[dict[str, object]] = []
    for case in CASES:
        if city is not None and city != case["location"]:
            continue
        if case_type is not None and case_type != case["case_type"]:
            continue
        if min_area is not None:
            area = case["area"]
            if not isinstance(area, int) or min_area > area:
                continue
        result.append(case)
    return result

@app.get("/cases/{case_id}", response_model=CaseOut)
def get_case(case_id: int) -> dict[str, object]:
    for case in CASES:
        if case["id"] == case_id:
            return case
    raise CaseNotFoundError(case_id)

@app.exception_handler(CaseNotFoundError)
async def case_not_found_handler(request: Request, exc: CaseNotFoundError) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"message": f"案例 {exc.case_id} 不存在，请检查编号"}
    )