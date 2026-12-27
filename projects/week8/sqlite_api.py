import sqlite3
import csv, io
from contextlib import closing
from pathlib import Path

from fastapi import FastAPI, Request, Response, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from case_model import CaseCreate

DB_PATH = Path(__file__).resolve().parent / "cases.db"

def query(sql: str, params: tuple = ()) -> list[tuple]:
    """只读：拿数据"""
    with closing(sqlite3.connect(DB_PATH)) as conn:
        return conn.execute(sql, params).fetchall()

def execute(sql: str, params: tuple = ()) -> tuple[int, int]:
    """写：返回 (受影响行数, 新插入的 id)"""
    with closing(sqlite3.connect(DB_PATH)) as conn:
        cur = conn.execute(sql, params)
        conn.commit()
        return cur.rowcount, (cur.lastrowid or 0)


class CaseOut(BaseModel):
    id: int
    name: str
    location: str
    case_type: str
    area: int | None = None

class CaseNotFoundError(Exception):
    def __init__(self, case_id: int) -> None:
        self.case_id = case_id


def to_out(row: tuple) -> CaseOut:
    return CaseOut(
        id=row[0],
        name=row[1],
        location=row[2],
        case_type=row[3],
        area=int(row[4]) if row[4].strip() else None,
    )





def build_where(
        keyword: str | None,
        city: str | None,
        case_type: str | None,
        min_area: int | None
    ):
    where, params = [], []
    if keyword is not None:
        where.append("name LIKE ?")
        params.append(f"%{keyword}%")
    if city is not None:
        where.append("location = ?")
        params.append(city)
    if case_type is not None:
        where.append("case_type = ?")
        params.append(case_type)
    if min_area is not None:
        where.append("area > ?")
        params.append(min_area)
    return (" WHERE " + " AND ".join(where)) if where else "", params



app = FastAPI(
    title="建筑案例 API v3",
    description="建筑案例的增删改查服务。数据来源: cases.db",
    version="3.0.0",
    )

@app.post(
    "/cases", status_code=status.HTTP_201_CREATED, response_model=CaseOut, tags=["案例管理"],
    summary="创建符合要求的新案例",
    response_description="添加了新建案例的案例列表",
    )
def create_case(case: CaseCreate) -> CaseOut:
    _, id = execute(
        "INSERT INTO cases (name, location, case_type, area) VALUES (?, ?, ?, ?)",
        (case.name, case.location, case.case_type, case.area)
    )
    return CaseOut(id=id, **case.model_dump())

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
    where, params = build_where(keyword, city, case_type, min_area)
    rows = query(("SELECT id, name, location, case_type, area FROM cases " + where + " ORDER BY id"), tuple(params))
    case = []
    for r in rows:
        c = CaseOut(
            id=r[0],
            name=r[1],
            location=r[2],
            case_type=r[3],
            area=r[4]  
        )
        case.append(c)
    return case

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
    where, params = build_where(keyword, city, case_type, min_area)
    rows = query(("SELECT id, name, location, case_type, area FROM cases " + where + " ORDER BY id"), tuple(params))
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["序号", "案例名", "城市", "类型", "面积"])
    for r in rows:
        w.writerow([r[0], r[1], r[2], r[3], r[4]])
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
    row = query("SELECT id, name, location, case_type, area FROM cases WHERE id = ?", (case_id,))
    for r in row:
        case = CaseOut(
            id=r[0],
            name=r[1],
            location=r[2],
            case_type=r[3],
            area=r[4]
        )
        return case
    raise CaseNotFoundError(case_id)
    
    

@app.put("/cases/{case_id}", response_model=CaseOut, tags=["案例管理"],
    summary="通过 ID 定位并修改对应的案例信息",
    response_description="修改后的案例信息",
    )
def update_case(case_id: int, case: CaseCreate) -> CaseOut:
    n, _ = execute(
        "UPDATE cases SET name = ?, location = ?, case_type = ?, area = ? WHERE id = ?",
        (case.name, case.location, case.case_type, case.area, case_id)
    )
    if n == 0:
        raise CaseNotFoundError(case_id)
    return CaseOut(id=case_id, **case.model_dump())

@app.delete("/cases/{case_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["案例管理"],
    summary="通过 ID 定位并删除对应的案例信息",
    response_description="无返回内容",
    )
def delete_case(case_id: int) -> None:
    n, _ = execute("DELETE FROM cases WHERE id = ?", (case_id,))
    if n == 0:
        raise CaseNotFoundError(case_id)

@app.exception_handler(CaseNotFoundError)
async def case_not_found_handler(request: Request, exc: CaseNotFoundError) -> JSONResponse:
    return JSONResponse(
        status_code=404,
        content={"message": f"案例 {exc.case_id} 不存在，请检查编号"}
    )