from pydantic import BaseModel, Field

class CaseCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=30, description="案例名称")
    location: str = Field(..., min_length=2, max_length=30, description="所在城市")
    case_type: str = Field(..., min_length=2, max_length=10, description="案例类型")
    area: int | None = Field(None, gt=0, description="建筑面积（选填）")