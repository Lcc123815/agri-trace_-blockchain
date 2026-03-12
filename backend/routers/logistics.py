"""
运输方接口
"""
from typing import List
from datetime import datetime
import json

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.models import (
    Product, ProductStatus, User, UserRole, TraceStage, StageType, get_db
)
from backend.routers.auth import get_current_user


router = APIRouter(prefix="/api/logistics", tags=["logistics"])


def check_logistics_role(user: User):
    """检查运输方权限"""
    if user.role != UserRole.LOGISTICS:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Logistics permission required"
        )


@router.get("/completed-tasks")
def get_completed_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取运输方已完成的任务列表"""
    check_logistics_role(current_user)
    
    # 查询运输方完成的环节
    logistics_stages = db.query(TraceStage).filter(
        TraceStage.operator_id == current_user.id,
        TraceStage.stage_type == StageType.LOGISTICS
    ).order_by(TraceStage.created_at.desc()).all()
    
    result = []
    for stage in logistics_stages:
        product = db.query(Product).filter(
            Product.product_code == stage.product_code
        ).first()
        
        if product:
            result.append({
                "id": product.id,
                "product_code": product.product_code,
                "product_name": product.product_name,
                "category": product.category,
                "current_status": product.current_status.value,
                "completed_at": stage.created_at,
                "qr_code": stage.next_qr_code,
                "qr_type": "handoff",
            })
    
    return result
