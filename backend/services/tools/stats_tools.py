"""
统计工具实现
"""

import json
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.models import (
    Product,
    ProductStatus,
    User,
    UserRole,
    TraceStage,
    BlockchainBlock,
)


def stats_summary_impl(db: Session) -> str:
    """
    获取系统统计摘要

    Args:
        db: SQLAlchemy Session

    Returns:
        JSON 格式的统计信息字符串
    """
    # 商品统计
    total_products = db.query(func.count(Product.id)).scalar() or 0

    status_distribution = {}
    for status in ProductStatus:
        count = (
            db.query(func.count(Product.id))
            .filter(Product.current_status == status)
            .scalar()
            or 0
        )
        status_distribution[status.value] = count

    # 计算完成率
    completed_count = status_distribution.get("completed", 0)
    completion_rate = (
        (completed_count / total_products * 100) if total_products > 0 else 0
    )

    # 用户统计
    total_users = db.query(func.count(User.id)).scalar() or 0

    role_distribution = {}
    for role in UserRole:
        count = db.query(func.count(User.id)).filter(User.role == role).scalar() or 0
        role_distribution[role.value] = count

    # 溯源统计
    total_stages = db.query(func.count(TraceStage.id)).scalar() or 0
    total_blocks = db.query(func.count(BlockchainBlock.id)).scalar() or 0

    return json.dumps(
        {
            "products": {
                "total": total_products,
                "status_distribution": status_distribution,
                "completion_rate": round(completion_rate, 2),
            },
            "users": {
                "total": total_users,
                "role_distribution": role_distribution,
            },
            "traceability": {
                "total_stages": total_stages,
                "total_blocks": total_blocks,
            },
        },
        ensure_ascii=False,
    )
