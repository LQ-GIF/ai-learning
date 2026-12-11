from pathlib import Path
import csv

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from case_model import CaseCreate


CSV_PATH = Path(__file__).resolve().parent.parent / "week5" / "building_case_tool" / "cases.csv"

def load_rows() -> list[dict[str, str]]:
    with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def to_out(row: dict[str, str], idx: int) -> dict[str, object]:
    return {
        "id": idx,
        "name": row['案例名'],
        "location": row['城市'],
        "case_type": row['类型'],
        "area": int(row["面积"])
    }
    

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

@app.post("/cases", status_code=status.HTTP_201_CREATED, response_model=CaseOut)  # 暂时只接 POST 的新增，GET 直接读 CSV，W8 用 SQLite 统一
def create_case(case: CaseCreate) -> dict[str, object]:
    record = case.model_dump()
    record["id"] = len(CASES) + 1
    record["internal_note"] = "仅内部可见"
    CASES.append(record)
    return record

@app.get("/cases", response_model=list[CaseOut])
def list_cases(
    keyword: str | None = None,
    city: str | None = None,
    case_type: str | None = None,
    min_area: int | None = None,
) -> list[dict[str, object]]:
    numbered = list(enumerate(load_rows(), 1))

    if keyword is not None:
        numbered = [(i, r) for i, r in numbered if keyword in r['案例名']]
    if city is not None:
        numbered = [(i, r) for i, r in numbered if city == r['城市']]
    if case_type is not None:
        numbered = [(i, r) for i, r in numbered if case_type == r['类型']]
    if min_area is not None:
        numbered = [(i, r) for i, r in numbered if min_area <= int(r['面积'])]
    return [to_out(r, i) for i, r in numbered]

@app.get("/cases/{case_id}", response_model=CaseOut)
def get_case(case_id: int) -> dict[str, object]:
    for i, r in enumerate(load_rows(), 1):
        if i == case_id:
            return to_out(r, i)
    raise CaseNotFoundError(case_id)

@app.exception_handler(CaseNotFoundError)
async def case_not_found_handler(request: Request, exc: CaseNotFoundError) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"message": f"案例 {exc.case_id} 不存在，请检查编号"}
    )