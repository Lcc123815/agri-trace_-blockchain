"""
数据库初始化脚本
直接运行: python3 init_db.py
"""
from backend.main import ensure_default_users, ensure_schema_updates
from backend.models import Base, engine


def main():
    """
    2026-03-15
    README 里已经约定了 `python3 init_db.py` 作为初始化入口。
    这里显式提供脚本，避免文档写了但文件不存在，第一次运行就卡住。
    """
    Base.metadata.create_all(bind=engine)
    ensure_schema_updates()
    ensure_default_users()
    print("数据库表结构和默认测试账号已初始化完成。")


if __name__ == "__main__":
    main()
