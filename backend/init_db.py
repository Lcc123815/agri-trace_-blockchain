"""
数据库初始化脚本
直接运行: python3 -m backend.init_db
"""
from backend.app import ensure_default_users, ensure_schema_updates
from backend.models import Base, engine


def main():
    """
    2026-03-15
    初始化入口已经移到 backend 包内，避免项目根目录继续堆脚本。
    保持单独脚本是为了首次部署时能显式补库和补默认账号。
    """
    Base.metadata.create_all(bind=engine)
    ensure_schema_updates()
    ensure_default_users()
    print("数据库表结构和默认测试账号已初始化完成。")


if __name__ == "__main__":
    main()
