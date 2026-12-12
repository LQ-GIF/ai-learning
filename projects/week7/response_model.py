from pathlib import Path
import io
import csv

from fastapi import FastAPI, Request, Response, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from case_model import CaseCreate


CSV_PATH = Path(__file__).resolve().parent.parent / "week5" / "building_case_tool" / "cases.csv"


class CaseOut(BaseModel):
    id: int
    name: str
    location: str
    case_type: str
    area: int | None = None

class CaseNotFoundError(Exception):
    def __init__(self, case_id: int) -> None:
        self.case_id = case_id


def load_rows() -> list[dict[str, str]]:
    with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def to_out(row: dict[str, str], idx: int) -> CaseOut:
    return CaseOut(
        id=idx,
        name=row["案例名"],
        location=row["城市"],
        case_type=row["类型"],
        area=int(row["面积"]) if row['面积'].strip() else None,
    )


def next_id() -> int:
    return max((c.id for c in CASES), default=0) + 1


def filter_cases(
        keyword: str | None,
        city: str | None,
        case_type: str | None,
        min_area: int | None
) -> list[CaseOut]:
    rows = list(CASES)
    if keyword is not None:
        rows = [c for c in rows if keyword in c.name]
    if city is not None:
        rows = [c for c in rows if city == c.location]
    if case_type is not None:
        rows = [c for c in rows if case_type == c.case_type]
    if min_area is not None:
        rows = [c for c in rows if c.area is not None and min_area <= c.area]
    return rows


app = FastAPI(
    title="建筑案例 API v2",
    description="建筑案例的增删改查服务。数据来源: projects/week5/building_case_tool/cases.csv",
    version="2.0.0",
    )
CASES: list[CaseOut] = [to_out(r, i) for i, r in enumerate(load_rows(), 1)]

@app.post(
    "/cases", status_code=status.HTTP_201_CREATED, response_model=CaseOut, tags=["案例管理"],
    summary="创建符合要求的新案例",
    response_description="添加了新建案例的案例列表",
    )
def create_case(case: CaseCreate) -> CaseOut:
    new_case = CaseOut(id=next_id(), **case.model_dump())
    CASES.append(new_case)
    return new_case

@app.get(
    "/cases", response_model=list[CaseOut], tags=["案例管理"],
    summary="按条件筛选案例",
    response_description="符合条件的案例列表",
    )
def list_cases(
    keyword: str | None = None,
    city: str | None = None,
    case_type: str | None = None,
    min_area: int | None = None,
) -> list[CaseOut]:
    return filter_cases(keyword, city, case_type, min_area)

@app.get("/cases/export", tags=["案例管理"],
    summary="按条件筛选并导出案例",
    response_description="记录符合条件案例的 CSV 文件",
    )
def export_cases(
    keyword: str | None = None,
    city: str | None = None,
    case_type: str | None = None,
    min_area: int | None = None,
) -> Response:
    rows = filter_cases(keyword, city, case_type, min_area)
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["序号", "案例名", "城市", "类型", "面积"])
    for i, c in enumerate(rows, 1):
        w.writerow([i, c.name, c.location, c.case_type, c.area])
    return Response(
        content="\ufeff" + buf.getvalue(),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="cases.csv"'},
    )

@app.get("/cases/{case_id}", response_model=CaseOut, tags=["案例管理"],
    summary="通过 ID 定位对应的单个案例数据",
    response_description="ID 对应的案例信息",
    )
def get_case(case_id: int) -> CaseOut:
    for c in CASES:
        if c.id == case_id:
            return c
    raise CaseNotFoundError(case_id)

@app.put("/cases/{case_id}", response_model=CaseOut, tags=["案例管理"],
    summary="通过 ID 定位并修改对应的案例信息",
    response_description="修改后的案例信息",
    )
def update_case(case_id: int, case: CaseCreate) -> CaseOut:
    for i, c in enumerate(CASES):
        if c.id == case_id:
            CASES[i] = CaseOut(id=case_id, **case.model_dump())
            return CASES[i]
    raise CaseNotFoundError(case_id)

@app.delete("/cases/{case_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["案例管理"],
    summary="通过 ID 定位并删除对应的案例信息",
    response_description="无返回内容",
    )
def delete_case(case_id: int) -> None:
    for i, c in enumerate(CASES):
        if c.id == case_id:
            CASES.pop(i)
            return None
    raise CaseNotFoundError(case_id)

@app.exception_handler(CaseNotFoundError)
async def case_not_found_handler(request: Request, exc: CaseNotFoundError) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"message": f"案例 {exc.case_id} 不存在，请检查编号"}
    )