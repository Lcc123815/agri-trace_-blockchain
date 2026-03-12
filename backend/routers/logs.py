"""
操作日志接口
"""
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.models import OperationLog, User, UserRole, get_db
from backend.routers.auth import get_current_user


router = APIRouter(prefix="/api/admin/logs", tags=["admin-logs"])


class LogOut(BaseModel):
    id: int
    username: str
    role: str
    action: str
    resource_type: str
    resource_id: Optional[str] = None
    details: Optional[str] = None
    ip_address: Optional[str] = None
    timestamp: datetime
    
    model_config = {"from_attributes": True}


def check_admin_role(user: User):
    """检查管理员权限"""
    if user.role not in (UserRole.SUPER_ADMIN, UserRole.ADMIN, UserRole.AUDITOR):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin or auditor permission required"
        )


@router.get("/operations", response_model=List[LogOut])
def list_operation_logs(
    username: Optional[str] = None,
    action: Optional[str] = None,
    resource_type: Optional[str] = None,
    limit: int = Query(default=100, le=1000),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取操作日志列表"""
    check_admin_role(current_user)
    
    query = db.query(OperationLog)
    
    if username:
        query = query.filter(OperationLog.username.contains(username))
    if action:
        query = query.filter(OperationLog.action == action)
    if resource_type:
        query = query.filter(OperationLog.resource_type == resource_type)
    
    logs = query.order_by(OperationLog.timestamp.desc()).limit(limit).all()
    
    return [
        LogOut(
            id=log.id,
            username=log.username,
            role=log.role,
            action=log.action,
            resource_type=log.resource_type,
            resource_id=log.resource_id,
            details=log.details,
            ip_address=log.ip_address,
            timestamp=log.timestamp
        )
        for log in logs
    ]
