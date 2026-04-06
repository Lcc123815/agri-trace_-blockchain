"""
日志查询工具实现
"""

import json
from sqlalchemy.orm import Session

from backend.models import OperationLog


def log_search_impl(
    db: Session, action: str = None, username: str = None, limit: int = 10
) -> str:
    """
    搜索操作日志

    Args:
        db: SQLAlchemy Session
        action: 操作类型
        username: 用户名
        limit: 返回数量限制

    Returns:
        JSON 格式的日志列表字符串
    """
    # 参数校验
    limit = min(max(limit, 1), 50)  # 限制在1-50之间

    query = db.query(OperationLog)

    if action:
        query = query.filter(OperationLog.action == action.strip())

    if username:
        query = query.filter(OperationLog.username.contains(username.strip()))

    logs = query.order_by(OperationLog.timestamp.desc()).limit(limit).all()

    if not logs:
        return json.dumps(
            {"message": "未找到符合条件的日志", "count": 0}, ensure_ascii=False
        )

    result = [
        {
            "log_id": log.id,
            "username": log.username,
            "role": log.role,
            "action": log.action,
            "resource_type": log.resource_type,
            "resource_id": log.resource_id,
            "details": log.details,
            "ip_address": log.ip_address,
            "timestamp": log.timestamp.isoformat() if log.timestamp else None,
        }
        for log in logs
    ]

    return json.dumps({"count": len(result), "logs": result}, ensure_ascii=False)
