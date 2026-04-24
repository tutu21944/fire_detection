# -*- coding: utf-8 -*-
"""
明火违规行为检测 - YOLOv8 迁移学习训练脚本（修复版）
业务目标：识别图片中的明火，输出安全/违规判定
基线要求：验证集 mAP@0.5 ≥ 0.75
"""
import os
import shutil
import random
import kagglehub
from tqdm import tqdm
from ultralytics import YOLO

# ===================== 1. 下载 Kaggle 明火数据集 =====================
print("正在下载明火数据集...")
dataset_path = kagglehub.dataset_download("phylake1337/fire-dataset")
print(f"数据集下载完成，根路径：{dataset_path}")

# 【关键修复】先打印数据集目录结构，确认实际文件位置
print("\n=== 数据集根目录下的文件/文件夹 ===")
for item in os.listdir(dataset_path):
    print(f" - {os.path.join(dataset_path, item)}")

# 动态找到 fire_images 和 non_fire_images 文件夹
fire_dir = None
non_fire_dir = None
for root, dirs, files in os.walk(dataset_path):
    if "fire_images" in dirs:
        fire_dir = os.path.join(root, "fire_images")
    if "non_fire_images" in dirs:
        non_fire_dir = os.path.join(root, "non_fire_images")
    if fire_dir and non_fire_dir:
        break

# 校验路径是否存在
if not fire_dir or not os.path.exists(fire_dir):
    raise FileNotFoundError(f"未找到 fire_images 文件夹，路径：{fire_dir}")
if not non_fire_dir or not os.path.exists(non_fire_dir):
    raise FileNotFoundError(f"未找到 non_fire_images 文件夹，路径：{non_fire_dir}")

print(f"\n✅ 找到明火图片路径：{fire_dir}")
print(f"✅ 找到非明火图片路径：{non_fire_dir}")

# ===================== 2. 数据集格式转换（转为 YOLO 标准格式） =====================
# 定义 YOLO 数据集目录结构
ROOT_DIR = "./fire_detection_dataset"
TRAIN_IMG = os.path.join(ROOT_DIR, "images/train")
VAL_IMG = os.path.join(ROOT_DIR, "images/val")
TRAIN_LABEL = os.path.join(ROOT_DIR, "labels/train")
VAL_LABEL = os.path.join(ROOT_DIR, "labels/val")

# 创建目录
os.makedirs(TRAIN_IMG, exist_ok=True)
os.makedirs(VAL_IMG, exist_ok=True)
os.makedirs(TRAIN_LABEL, exist_ok=True)
os.makedirs(VAL_LABEL, exist_ok=True)

# 划分训练集/验证集（8:2 比例）
VAL_SPLIT = 0.2


def convert_to_yolo_format(source_dir, label_id):
    """将原始图片转换为 YOLO 格式（明火目标框：整张图为目标）"""
    img_list = [f for f in os.listdir(source_dir) if f.endswith(('.jpg', '.png', '.jpeg'))]
    if not img_list:
        print(f"⚠️  警告：{source_dir} 中未找到图片文件！")
        return
    random.shuffle(img_list)
    split_idx = int(len(img_list) * (1 - VAL_SPLIT))

    # 训练集
    for img_name in tqdm(img_list[:split_idx], desc=f"处理训练集 {label_id}"):
        img_path = os.path.join(source_dir, img_name)
        shutil.copy(img_path, os.path.join(TRAIN_IMG, img_name))

        # 创建标签文件（明火：标签0，框为整张图）
        txt_name = os.path.splitext(img_name)[0] + ".txt"
        with open(os.path.join(TRAIN_LABEL, txt_name), "w") as f:
            f.write(f"{label_id} 0.5 0.5 1.0 1.0\n")  # 归一化坐标

    # 验证集
    for img_name in tqdm(img_list[split_idx:], desc=f"处理验证集 {label_id}"):
        img_path = os.path.join(source_dir, img_name)
        shutil.copy(img_path, os.path.join(VAL_IMG, img_name))

        txt_name = os.path.splitext(img_name)[0] + ".txt"
        with open(os.path.join(VAL_LABEL, txt_name), "w") as f:
            f.write(f"{label_id} 0.5 0.5 1.0 1.0\n")


# 执行转换（fire=0, non_fire=1）
convert_to_yolo_format(fire_dir, 0)
convert_to_yolo_format(non_fire_dir, 1)

# 创建 YOLO 数据集配置文件
yaml_content = """
path: ./fire_detection_dataset  # 数据集根目录
train: images/train             # 训练集图片路径
val: images/val                 # 验证集图片路径
names:
  0: fire                       # 类别0：明火
  1: non_fire                   # 类别1：无明火
"""
with open("fire_config.yaml", "w", encoding="utf-8") as f:
    f.write(yaml_content)
print("✅ YOLO 数据集配置文件 fire_config.yaml 已生成")

# ===================== 3. YOLOv8 迁移学习训练 =====================
print("\n开始 YOLOv8 迁移学习训练...")
# 加载预训练权重（yolov8n.pt 轻量级，适合快速训练）
model = YOLO("yolov8n.pt")

# 训练参数（满足 mAP@0.5≥0.75 基线）
model.train(
    data="fire_config.yaml",  # 数据集配置
    epochs=100,  # 训练轮次
    imgsz=640,  # 输入图片尺寸
    batch=16,  # 批次大小
    patience=10,  # 早停策略
    save=True,  # 保存最优权重
    pretrained=True,  # 使用预训练权重
    optimizer="Adam",  # 优化器
    lr0=0.001,  # 初始学习率
    lrf=0.01,  # 最终学习率
    warmup_epochs=3,  # 预热轮次
    val=True,  # 开启验证
    device=0 if os.name != 'nt' else 'cpu',  # Windows 默认用 CPU，有 GPU 可改 0
    project="fire_detection",  # 项目文件夹
    name="fire_yolov8n"  # 训练结果文件夹
)


# ===================== 4. 安全判定推理脚本 =====================
def safety_judge(image_path):
    """
    业务规则：识别明火 → 输出违规/安全判定
    :param image_path: 待检测图片路径
    :return: 判定结果
    """
    # 加载训练好的最优模型
    best_model = YOLO("./fire_detection/fire_yolov8n/weights/best.pt")
    # 推理
    results = best_model(image_path)

    # 判定规则：检测到明火 → 违规，否则 → 安全
    has_fire = any(box.cls == 0 for box in results[0].boxes)
    if has_fire:
        return "❌ 违规：检测到明火！"
    else:
        return "✅ 安全：未检测到明火"


# 测试推理
if __name__ == "__main__":
    # 替换为你的测试图片路径
    test_img = "./test_fire.jpg"
    if os.path.exists(test_img):
        result = safety_judge(test_img)
        print(f"检测结果：{result}")
    else:
        print(f"⚠️  测试图片不存在：{test_img}，跳过推理测试")