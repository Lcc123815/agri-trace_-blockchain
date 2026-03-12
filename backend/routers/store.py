"""
商店接口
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


router = APIRouter(prefix="/api/store", tags=["store"])


def check_store_role(user: User):
    """检查商店权限"""
    if user.role != UserRole.STORE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Store permission required"
        )


@router.get("/completed-tasks")
def get_completed_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取商店已完成的任务列表"""
    check_store_role(current_user)
    
    # 查询商店完成的环节
    store_stages = db.query(TraceStage).filter(
        TraceStage.operator_id == current_user.id,
        TraceStage.stage_type == StageType.STORE
    ).order_by(TraceStage.created_at.desc()).all()
    
    result = []
    for stage in store_stages:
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
                "qr_type": "consumer",
            })
    
    return result
