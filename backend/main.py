"""
新版溯源系统主应用 - 链式二维码流程
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from sqlalchemy import inspect, text
from passlib.context import CryptContext

from backend.models import Base, SessionLocal, User, UserRole, engine
from backend.routers import auth, product_admin, trace, user_admin, logs, farmer, logistics, factory, store, approval, system_settings, blockchain_admin


# 创建数据库表
Base.metadata.create_all(bind=engine)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def ensure_schema_updates():
    """
    2026-03-12
    当前项目还没有正式迁移系统，新增字段需要在启动时补齐。
    这里只做最小增量补列，避免老库直接跑新代码时报缺字段。
    """
    inspector = inspect(engine)
    column_updates = {
      "users": [("avatar_url", "VARCHAR(255)")],
      "user_profile_change_requests": [("avatar_url", "VARCHAR(255)")],
      "onboarding_applications": [("avatar_url", "VARCHAR(255)")],
      "products_v2": [("scan_count", "INTEGER NOT NULL DEFAULT 0"), ("trace_view_count", "INTEGER NOT NULL DEFAULT 0")],
      "system_settings": [
          ("service_model_name", "VARCHAR(128)"),
          ("service_model_provider", "VARCHAR(64)"),
          ("service_model_base_url", "VARCHAR(255)"),
          ("service_model_api_key", "VARCHAR(255)"),
          ("service_knowledge_base", "TEXT"),
      ],
    }

    with engine.begin() as conn:
        for table_name, columns in column_updates.items():
            if not inspector.has_table(table_name):
                continue
            existing_columns = {column["name"] for column in inspector.get_columns(table_name)}
            for column_name, column_type in columns:
                if column_name in existing_columns:
                    continue
                conn.execute(text(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}"))


def ensure_default_users():
    """
    2026-03-15
    当前启动页会展示默认测试账号，所以后端启动时必须保证这些账号真实存在。
    这里按“缺谁补谁”的方式初始化，避免用户第一次运行就看到 401，
    也避免覆盖已经改过密码或资料的现有账号。
    """
    default_users = [
        ("admin", "123123", UserRole.SUPER_ADMIN, "系统管理员", "平台管理中心", "13800000000"),
        ("farmer01", "123123", UserRole.FARMER, "张三", "示范种植基地", "13800000001"),
        ("logistics01", "123123", UserRole.LOGISTICS, "李四", "顺丰冷链", "13800000002"),
        ("factory01", "123123", UserRole.FACTORY, "王五", "鲜果加工厂", "13800000003"),
        ("store01", "123123", UserRole.STORE, "赵六", "社区生鲜店", "13800000004"),
    ]

    db = SessionLocal()
    try:
        existing_users = {
            user.username: user
            for user in db.query(User).filter(User.username.in_([item[0] for item in default_users])).all()
        }

        for username, password, role, real_name, company_name, contact_phone in default_users:
            if username in existing_users:
                continue
            db.add(
                User(
                    username=username,
                    password_hash=pwd_context.hash(password),
                    role=role,
                    real_name=real_name,
                    company_name=company_name,
                    contact_phone=contact_phone,
                    is_active=True,
                )
            )
        db.commit()
    finally:
        db.close()


ensure_schema_updates()
ensure_default_users()

app = FastAPI(title="Agricultural Traceability System - QR Chain")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 静态文件服务
upload_dir = Path("uploads")
upload_dir.mkdir(exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

qrcode_dir = Path("qrcodes")
qrcode_dir.mkdir(exist_ok=True)
app.mount("/qrcodes", StaticFiles(directory="qrcodes"), name="qrcodes")

# 注册路由
app.include_router(auth.router)  # 认证
app.include_router(product_admin.router)  # 管理员商品管理
app.include_router(farmer.router)  # 农户
app.include_router(logistics.router)  # 运输方
app.include_router(factory.router)  # 工厂
app.include_router(store.router)  # 商店
app.include_router(trace.router)  # 溯源链
app.include_router(user_admin.router)  # 用户管理
app.include_router(logs.router)  # 操作日志
app.include_router(approval.router)  # 审核与入驻
app.include_router(system_settings.router)  # 系统配置
app.include_router(blockchain_admin.router)  # 区块链看板


@app.get("/")
def root():
    return {
        "message": "Agricultural Traceability System",
        "version": "2.0",
        "description": "QR Code Chain-based Traceability"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}
