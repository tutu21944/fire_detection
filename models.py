from sqlmodel import SQLModel, Field
from datetime import date
from typing import Optional

# 施工队表
class Team(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str  # 施工队名称

# 采区表
class Area(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str  # 采区名称

# 安全检查记录表（核心）
class FireInspection(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)

    inspection_date: date               # 检查日期
    team_id: int = Field(foreign_key="team.id")  # 施工队
    area_id: int = Field(foreign_key="area.id") # 采区
    shift: str                         # 班组
    photo_path: str                    # 图片路径
    is_safe: bool                      # 安全结果（True=安全，False=违规）

    # 管理字段
    created_at: Optional[str] = Field(default=None)
    updated_at: Optional[str] = Field(default=None)