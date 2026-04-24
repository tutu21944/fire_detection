# 🔥 明火安全智能检测系统 — 项目说明文档
**完整端到端系统：图片上传 → AI明火检测 → 结果入库 → 前端展示**
**基于 YOLOv8 + FastAPI + SQLModel + SQLite**

---

# 1. 项目介绍
本项目用于**施工现场/采区的明火违规行为自动检测**，实现：
- 图片上传与安全检测
- AI 模型自动判断是否存在明火
- 检测结果自动存入数据库
- 支持施工队、采区、班组信息管理
- 支持分页查询、条件筛选
- 前后端分离，可直接对接业务系统

---

# 2. 项目结构
```
fire_detection/
├─ main.py              # FastAPI 主程序（接口入口）
├─ database.py          # 数据库连接配置
├─ models.py            # 数据库表结构（SQLModel）
├─ schemas.py           # 请求/响应数据校验（Pydantic）
├─ services.py          # 业务逻辑 + AI模型推理
├─ best.pt              # YOLOv8训练好的明火检测模型
├─ test.html            # 前端测试页面（上传图片+查看结果）
├─ fire_inspection.db   # SQLite数据库（自动生成）
├─ uploads/             # 上传图片保存目录
└─ README.md            # 本说明文档
```

---

# 3. 环境安装
打开终端，执行：
```bash
pip install fastapi uvicorn sqlmodel pydantic python-multipart ultralytics pillow
```

---

# 4. 启动项目
## 方式1：PyCharm 直接运行（推荐）
1. 打开 `main.py`
2. 右键 → 运行
3. 看到以下日志代表启动成功：
```
Uvicorn running on http://127.0.0.1:8001
```

## 方式2：命令行启动
```bash
python main.py
```

---

# 5. 访问与使用
## ① 后端接口文档（测试接口）
浏览器打开：
```
http://127.0.0.1:8001/docs
```

## ② 前端上传检测页面
**双击打开 `test.html`**
功能：
- 上传现场图片
- 填写施工队、采区、日期、班组
- 一键检测是否存在明火
- 自动显示安全/违规结果

---

# 6. 核心功能说明
## 6.1 图片上传与检测接口
- **地址**：`POST /inspect`
- **功能**：上传图片 → AI检测 → 保存结果
- **返回**：是否安全、记录ID、图片路径

## 6.2 记录查询接口
- **地址**：`GET /inspections`
- **支持**：分页、按施工队筛选、按采区筛选

## 6.3 AI明火检测
- 模型：YOLOv8
- 类别：0=fire（明火）
- 规则：检测到明火 → **违规（is_safe=False）**

---

# 7. 数据库说明
## 主要表：`FireInspection`
字段：
- `id` 记录ID
- `inspection_date` 检查日期
- `team_id` 施工队编号
- `area_id` 采区编号
- `shift` 班组
- `photo_path` 图片路径
- `is_safe` 是否安全
- `created_at` 创建时间

---

# 8. 常见问题
## 8.1 后端启动报错端口被占用
修改 `main.py` 端口：
```python
port=8001  # 可改为 8002 / 8003
```

## 8.2 前端显示 Failed to fetch
后端已配置跨域，确保后端正在运行。

## 8.3 模型找不到 best.pt
将训练好的 `best.pt` 放在项目根目录。

## 8.4 如何训练自己的模型
运行项目内 YOLO 训练脚本，生成 `best.pt` 替换即可。

---

# 9. 技术栈
- 深度学习：Ultralytics YOLOv8
- 后端框架：FastAPI
- 数据库：SQLite + SQLModel
- 前端：原生 HTML / JS
- 部署：Windows / Linux 通用

---

# 10. 作者与说明
- 用途：毕业设计、课程设计、企业安全检测系统
- 架构：三层架构（Model / Service / API）
- 可直接部署、可扩展、可二次开发

