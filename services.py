from sqlmodel import Session, select
from models import FireInspection
from schemas import InspectionCreate
from datetime import datetime
import shutil
import os

# 这里是关键！自动获取当前文件所在目录
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 自动拼接路径，Windows 绝对不会错
MODEL_PATH = os.path.join(BASE_DIR, "best.pt")

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ============================
# 加载 YOLO 模型
# ============================
try:
    from ultralytics import YOLO

    print("正在加载模型：", MODEL_PATH)
    print("文件是否存在：", os.path.exists(MODEL_PATH))

    if not os.path.exists(MODEL_PATH):
        raise Exception("模型文件 best.pt 不存在！请把它放到 services.py 同一目录下")

    model = YOLO(MODEL_PATH)
except Exception as e:
    print("模型加载失败，使用模拟检测：", str(e))
    model = None


# ============================
# 明火检测函数
# ============================
def detect_fire(image_path: str) -> bool:
    try:
        if model is None:
            return True  # 模型不存在时默认安全

        results = model(image_path)
        for r in results:
            if len(r.boxes) > 0:
                cls = int(r.boxes.cls[0].item())
                if cls == 0:
                    return False  # 有火 = 违规
        return True  # 无火 = 安全
    except:
        return True


# ============================
# 保存图片
# ============================
def save_image(file) -> str:
    filename = f"{datetime.now().strftime('%Y%m%d%H%M%S%f')}.jpg"
    path = os.path.join(UPLOAD_FOLDER, filename)
    with open(path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    return path


# ============================
# 创建记录
# ============================
def create_inspection(
        session: Session,
        data: InspectionCreate,
        photo_path: str,
        is_safe: bool
):
    db_item = FireInspection(
        **data.dict(),
        photo_path=photo_path,
        is_safe=is_safe,
        created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return db_item


# ============================
# 查询记录
# ============================
def get_inspections(
        session: Session,
        skip: int = 0,
        limit: int = 10,
        team_id: int = None,
        area_id: int = None
):
    query = select(FireInspection)
    if team_id:
        query = query.where(FireInspection.team_id == team_id)
    if area_id:
        query = query.where(FireInspection.area_id == area_id)
    return session.exec(query.offset(skip).limit(limit)).all()