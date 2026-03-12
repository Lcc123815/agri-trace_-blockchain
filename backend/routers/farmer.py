"""
农户接口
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


router = APIRouter(prefix="/api/farmer", tags=["farmer"])


class AssignedProductOut(BaseModel):
    """下发给农户的商品"""
    id: int
    product_code: str
    product_name: str
    category: str | None = None
    description: str | None = None
    template_images: List[str] = []
    assigned_at: datetime
    current_qr_code: str | None = None
    
    model_config = {"from_attributes": True}


def check_farmer_role(user: User):
    """检查农户权限"""
    if user.role != UserRole.FARMER:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Farmer permission required"
        )


@router.get("/assigned-products", response_model=List[AssignedProductOut])
def get_assigned_products(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取下发给当前农户的商品列表"""
    check_farmer_role(current_user)
    
    products = db.query(Product).filter(
        Product.assigned_farmer_id == current_user.id,
        Product.current_status == ProductStatus.CREATED
    ).order_by(Product.assigned_at.desc()).all()
    
    return [
        AssignedProductOut(
            id=p.id,
            product_code=p.product_code,
            product_name=p.product_name,
            category=p.category,
            description=p.description,
            template_images=json.loads(p.template_images) if p.template_images else [],
            assigned_at=p.assigned_at,
            current_qr_code=p.current_qr_code
        )
        for p in products
    ]


@router.get("/completed-tasks")
def get_completed_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取农户已完成的任务列表（已填写信息的）"""
    check_farmer_role(current_user)
    
    # 查询农户已填写的商品（状态不是created）
    products = db.query(Product).filter(
        Product.assigned_farmer_id == current_user.id,
        Product.current_status != ProductStatus.CREATED
    ).order_by(Product.updated_at.desc()).all()
    
    result = []
    for p in products:
        # 获取农户完成的时间（查询农户环节的记录）
        farmer_stage = db.query(TraceStage).filter(
            TraceStage.product_code == p.product_code,
            TraceStage.stage_type == StageType.FARMER
        ).first()
        
        # 判断是否被下一环节扫描
        is_scanned = p.current_status not in [ProductStatus.FARMER_FILLED]
        
        result.append({
            "id": p.id,
            "product_code": p.product_code,
            "product_name": p.product_name,
            "category": p.category,
            "current_status": p.current_status.value,
            "completed_at": farmer_stage.created_at if farmer_stage else None,
            "scan_count": 1 if is_scanned else 0,  # 是否被扫描
            "is_scanned": is_scanned,
            "qr_code": farmer_stage.next_qr_code if farmer_stage else None,
            "qr_type": "handoff",
        })
    
    return result
