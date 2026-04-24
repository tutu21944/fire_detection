from pydantic import BaseModel
from datetime import date

# 前端上传的请求
class InspectionCreate(BaseModel):
    inspection_date: date
    team_id: int
    area_id: int
    shift: str

# 响应格式
class InspectionResponse(InspectionCreate):
    id: int
    photo_path: str
    is_safe: bool

    class Config:
        from_attributes = True