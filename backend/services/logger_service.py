import json
from typing import Optional
from sqlalchemy.orm import Session

from backend.models import OperationLog, User


def log_operation(
    db: Session,
    user: User,
    action: str,
    resource_type: str,
    resource_id: Optional[str] = None,
    details: Optional[dict] = None,
    ip_address: Optional[str] = None
):
    """记录用户操作日志"""
    log = OperationLog(
        user_id=user.id,
        username=user.username,
        role=user.role.value,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        details=json.dumps(details, ensure_ascii=False) if details else None,
        ip_address=ip_address
    )
    db.add(log)
    db.commit()
    return log
