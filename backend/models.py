"""
新版溯源系统数据模型 - 链式二维码流程
"""

import os
from datetime import datetime
from enum import Enum
from pathlib import Path

from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    Enum as SAEnum,
    ForeignKey,
    Boolean,
    create_engine,
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker


"""
2026-04-09
默认仍保留本地 SQLite 回退，方便零配置调试；
正式运行统一通过 DATABASE_URL 切到 MySQL。
"""


def build_database_url() -> str:
    database_url = os.getenv("DATABASE_URL")
    if database_url:
        return database_url

    backend_dir = Path(__file__).resolve().parent
    data_dir = backend_dir / "data"
    data_dir.mkdir(parents=True, exist_ok=True)
    db_path = (data_dir / "traceability.db").resolve()
    return f"sqlite:///{db_path.as_posix()}"


SQLALCHEMY_DATABASE_URL = build_database_url()
is_sqlite = SQLALCHEMY_DATABASE_URL.startswith("sqlite")

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False} if is_sqlite else {},
    pool_pre_ping=not is_sqlite,
    pool_recycle=3600 if not is_sqlite else -1,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


class UserRole(str, Enum):
    """用户角色"""

    SUPER_ADMIN = "super_admin"
    ADMIN = "admin"
    FARMER = "farmer"
    LOGISTICS = "logistics"
    FACTORY = "factory"
    STORE = "store"
    AUDITOR = "auditor"


class StageType(str, Enum):
    """溯源环节类型"""

    ADMIN_CREATE = "admin_create"  # 管理员创建
    FARMER = "farmer"  # 农户填写
    LOGISTICS = "logistics"  # 运输方填写
    FACTORY = "factory"  # 工厂填写
    STORE = "store"  # 商店填写


class ProductStatus(str, Enum):
    """商品状态"""

    CREATED = "created"  # 已创建，等待农户
    FARMER_FILLED = "farmer_filled"  # 农户已填写，等待运输扫描
    FARMER_DONE = "farmer_done"  # 运输已扫描农户二维码
    LOGISTICS_FILLED = "logistics_filled"  # 运输已填写，等待工厂扫描
    LOGISTICS_DONE = "logistics_done"  # 工厂已扫描运输二维码
    FACTORY_FILLED = "factory_filled"  # 工厂已填写，等待商店扫描
    FACTORY_DONE = "factory_done"  # 商店已扫描工厂二维码
    STORE_DONE = "store_done"  # 商店已完成
    COMPLETED = "completed"  # 全部完成


class ReviewStatus(str, Enum):
    """审核状态"""

    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class InviteStatus(str, Enum):
    """邀请状态"""

    ACTIVE = "active"
    USED = "used"
    EXPIRED = "expired"


class User(Base):
    """用户表"""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(64), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(SAEnum(UserRole), nullable=False)
    real_name = Column(String(64), nullable=True)
    avatar_url = Column(String(255), nullable=True)
    company_name = Column(String(128), nullable=True)
    contact_phone = Column(String(32), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    qualification_docs = Column(Text, nullable=True)  # JSON
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )


class Product(Base):
    """商品模板（管理员创建）"""

    __tablename__ = "products_v2"

    id = Column(Integer, primary_key=True, index=True)
    product_code = Column(
        String(64), unique=True, index=True, nullable=False
    )  # 商品唯一编号
    product_name = Column(String(255), nullable=False)  # 商品名称
    category = Column(String(64), nullable=True)  # 类别
    template_images = Column(Text, nullable=True)  # JSON: 预设图片列表
    description = Column(Text, nullable=True)  # 描述

    # 状态管理
    current_status = Column(
        SAEnum(ProductStatus), default=ProductStatus.CREATED, nullable=False
    )

    # 下发管理
    assigned_farmer_id = Column(
        Integer, ForeignKey("users.id"), nullable=True
    )  # 下发给的农户
    assigned_at = Column(DateTime, nullable=True)  # 下发时间

    # 创建信息
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    # 当前二维码路径
    current_qr_code = Column(String(255), nullable=True)
    scan_count = Column(Integer, default=0, nullable=False)
    trace_view_count = Column(Integer, default=0, nullable=False)

    # 关系
    creator = relationship("User", foreign_keys=[created_by])
    assigned_farmer = relationship("User", foreign_keys=[assigned_farmer_id])
    stages = relationship(
        "TraceStage", back_populates="product", order_by="TraceStage.created_at"
    )


class TraceStage(Base):
    """溯源环节记录"""

    __tablename__ = "trace_stages"

    id = Column(Integer, primary_key=True, index=True)
    product_code = Column(
        String(64), ForeignKey("products_v2.product_code"), nullable=False, index=True
    )

    # 环节信息
    stage_type = Column(SAEnum(StageType), nullable=False)
    stage_order = Column(
        Integer, nullable=False
    )  # 环节顺序：0=创建, 1=农户, 2=运输, 3=工厂, 4=商店

    # 操作人信息
    operator_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    operator_name = Column(String(64), nullable=False)
    operator_company = Column(String(128), nullable=True)
    operator_phone = Column(String(32), nullable=True)

    # 环节数据
    stage_data = Column(Text, nullable=False)  # JSON: 该环节填写的具体数据
    images = Column(Text, nullable=True)  # JSON: 上传的图片列表

    # 区块链
    block_hash = Column(String(64), nullable=True)
    is_on_chain = Column(Boolean, default=False, nullable=False)

    # 生成的下一环节二维码
    next_qr_code = Column(String(255), nullable=True)

    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # 关系
    product = relationship("Product", back_populates="stages")
    operator = relationship("User", foreign_keys=[operator_id])


class BlockchainBlock(Base):
    """区块链区块"""

    __tablename__ = "blockchain_blocks_v2"

    id = Column(Integer, primary_key=True, index=True)
    block_index = Column(Integer, unique=True, nullable=False, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    data = Column(Text, nullable=False)  # JSON
    previous_hash = Column(String(64), nullable=False)
    hash = Column(String(64), unique=True, nullable=False, index=True)
    nonce = Column(Integer, default=0)

    # 关联信息
    product_code = Column(String(64), nullable=False, index=True)
    stage_type = Column(String(32), nullable=False)


class OperationLog(Base):
    """操作日志"""

    __tablename__ = "operation_logs_v2"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    username = Column(String(64), nullable=False)
    role = Column(String(32), nullable=False)
    action = Column(String(64), nullable=False)
    resource_type = Column(String(32), nullable=False)
    resource_id = Column(String(64), nullable=True)
    details = Column(Text, nullable=True)  # JSON
    ip_address = Column(String(64), nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    user = relationship("User", foreign_keys=[user_id])


class SystemSetting(Base):
    """系统基础配置"""

    __tablename__ = "system_settings"

    id = Column(Integer, primary_key=True, index=True)
    system_name = Column(String(128), nullable=False, default="农产品溯源管理系统")
    system_subtitle = Column(String(255), nullable=True)
    system_logo_url = Column(String(255), nullable=True)
    qr_logo_url = Column(String(255), nullable=True)
    company_name = Column(String(128), nullable=True)
    contact_phone = Column(String(32), nullable=True)
    contact_email = Column(String(128), nullable=True)
    service_model_name = Column(String(128), nullable=True)
    service_model_provider = Column(String(64), nullable=True)
    service_model_base_url = Column(String(255), nullable=True)
    service_model_api_key = Column(String(255), nullable=True)
    service_knowledge_base = Column(Text, nullable=True)
    # 飞书 Webhook 配置
    feishu_webhook_url = Column(String(512), nullable=True)
    feishu_webhook_secret = Column(String(128), nullable=True)
    feishu_push_enabled = Column(Boolean, default=False)
    # 飞书渠道配置
    feishu_app_id = Column(String(128), nullable=True)
    feishu_app_secret = Column(String(256), nullable=True)
    feishu_channel_enabled = Column(Boolean, default=False)
    updated_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    updater = relationship("User", foreign_keys=[updated_by])


class AISetting(Base):
    """AI 配置"""

    __tablename__ = "ai_settings"

    id = Column(Integer, primary_key=True, index=True)
    service_model_name = Column(String(128), nullable=True)
    service_model_provider = Column(String(64), nullable=True)
    service_model_base_url = Column(String(255), nullable=True)
    service_model_api_key = Column(String(255), nullable=True)
    service_knowledge_base = Column(Text, nullable=True)
    updated_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    updater = relationship("User", foreign_keys=[updated_by])


class FeishuSetting(Base):
    """飞书推送配置"""

    __tablename__ = "feishu_settings"

    id = Column(Integer, primary_key=True, index=True)
    webhook_url = Column(String(512), nullable=True)
    webhook_secret = Column(String(128), nullable=True)
    push_enabled = Column(Boolean, default=False, nullable=False)
    updated_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    updated_at = Column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )

    updater = relationship("User", foreign_keys=[updated_by])


class UserProfileChangeRequest(Base):
    """用户资料修改申请"""

    __tablename__ = "user_profile_change_requests"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    real_name = Column(String(64), nullable=True)
    avatar_url = Column(String(255), nullable=True)
    company_name = Column(String(128), nullable=True)
    contact_phone = Column(String(32), nullable=True)
    reason = Column(Text, nullable=True)
    status = Column(
        SAEnum(ReviewStatus), default=ReviewStatus.PENDING, nullable=False, index=True
    )
    review_comment = Column(Text, nullable=True)
    reviewed_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    applicant = relationship("User", foreign_keys=[user_id])
    reviewer = relationship("User", foreign_keys=[reviewed_by])


class OnboardingInvite(Base):
    """入驻邀请链接"""

    __tablename__ = "onboarding_invites"

    id = Column(Integer, primary_key=True, index=True)
    token = Column(String(128), unique=True, nullable=False, index=True)
    role = Column(SAEnum(UserRole), nullable=False)
    department_name = Column(String(128), nullable=False)
    note = Column(Text, nullable=True)
    status = Column(
        SAEnum(InviteStatus), default=InviteStatus.ACTIVE, nullable=False, index=True
    )
    expires_at = Column(DateTime, nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    creator = relationship("User", foreign_keys=[created_by])


class OnboardingApplication(Base):
    """通过邀请链接提交的入驻申请"""

    __tablename__ = "onboarding_applications"

    id = Column(Integer, primary_key=True, index=True)
    invite_id = Column(
        Integer, ForeignKey("onboarding_invites.id"), nullable=False, index=True
    )
    username = Column(String(64), nullable=False, unique=True, index=True)
    password_hash = Column(String(255), nullable=False)
    real_name = Column(String(64), nullable=False)
    avatar_url = Column(String(255), nullable=True)
    company_name = Column(String(128), nullable=False)
    contact_phone = Column(String(32), nullable=False)
    qualification_docs = Column(Text, nullable=True)
    status = Column(
        SAEnum(ReviewStatus), default=ReviewStatus.PENDING, nullable=False, index=True
    )
    review_comment = Column(Text, nullable=True)
    reviewed_by = Column(Integer, ForeignKey("users.id"), nullable=True)
    reviewed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    invite = relationship("OnboardingInvite", foreign_keys=[invite_id])
    reviewer = relationship("User", foreign_keys=[reviewed_by])


def get_db():
    """获取数据库会话"""
    from sqlalchemy.orm import Session

    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
