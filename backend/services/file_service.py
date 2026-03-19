import uuid
from typing import List
from fastapi import UploadFile
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parents[1]
UPLOAD_DIR = BACKEND_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


async def save_upload_file(file: UploadFile, subdir: str = "") -> str:
    """保存上传文件，返回相对路径"""
    # 创建子目录
    target_dir = UPLOAD_DIR / subdir
    target_dir.mkdir(parents=True, exist_ok=True)
    
    # 生成唯一文件名
    ext = Path(file.filename or "").suffix
    filename = f"{uuid.uuid4().hex}{ext}"
    file_path = target_dir / filename
    
    # 保存文件
    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)
    
    # 返回相对路径（对外约定固定为 uploads/...，不暴露 backend 物理目录）
    public_subdir = subdir.strip("/").strip()
    if public_subdir:
        return f"uploads/{public_subdir}/{filename}"
    return f"uploads/{filename}"


async def save_multiple_files(files: List[UploadFile], subdir: str = "") -> List[str]:
    """批量保存文件"""
    paths = []
    for file in files:
        path = await save_upload_file(file, subdir)
        paths.append(path)
    return paths
