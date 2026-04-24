import multiprocessing
multiprocessing.set_start_method('spawn', force=True)

from fastapi import FastAPI, UploadFile, Form, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session
from database import create_db_and_tables, get_session
from schemas import InspectionCreate, InspectionResponse
from services import save_image, detect_fire, create_inspection, get_inspections
from typing import List
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield

app = FastAPI(title="明火安全检测系统", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"message": "后端服务正常运行！"}

@app.post("/inspect", response_model=InspectionResponse)
def inspect(
    inspection_date: str = Form(...),
    team_id: int = Form(...),
    area_id: int = Form(...),
    shift: str = Form(...),
    photo: UploadFile = UploadFile(...),
    session: Session = Depends(get_session)
):
    photo_path = save_image(photo)
    is_safe = detect_fire(photo_path)
    data = InspectionCreate(
        inspection_date=inspection_date,
        team_id=team_id,
        area_id=area_id,
        shift=shift
    )
    return create_inspection(session, data, photo_path, is_safe)

@app.get("/inspections", response_model=List[InspectionResponse])
def list_inspections(
    skip: int = 0,
    limit: int = 10,
    team_id: int = Query(None),
    area_id: int = Query(None),
    session: Session = Depends(get_session)
):
    return get_inspections(session, skip, limit, team_id, area_id)

# 【关键】改成直接引用 app 对象，不写字符串
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,  # 直接传 app 对象，而不是 "main:app"
        host="127.0.0.1",
        port=8001,
        reload=False,
        workers=1
    )