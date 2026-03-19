"""
管理员商品管理接口 - 新版链式溯源
"""
from typing import List, Optional
from datetime import datetime
import json
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile, File, Form, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.models import (
    Product, TraceStage, StageType, ProductStatus, User, UserRole, get_db
)
from backend.routers.auth import get_current_user, get_password_hash
from backend.services.qrcode_service import generate_qrcode
from backend.services.file_service import save_multiple_files
from backend.services.logger_service import log_operation
from backend.services.url_builder import build_stage_qr_url, build_consumer_trace_url


router = APIRouter(prefix="/api/admin/products", tags=["admin-products"])


class ProductCreate(BaseModel):
    product_name: str
    category: Optional[str] = None
    description: Optional[str] = None


class ProductAssign(BaseModel):
    """下发商品给农户"""
    farmer_id: int


class ProductOut(BaseModel):
    id: int
    product_code: str
    product_name: str
    category: Optional[str] = None
    description: Optional[str] = None
    current_status: str
    template_images: List[str] = []
    current_qr_code: Optional[str] = None
    scan_count: int = 0
    trace_view_count: int = 0
    created_at: datetime
    
    model_config = {"from_attributes": True}


class ProductDetailOut(BaseModel):
    product: ProductOut
    stages: List[dict]
    creator_name: str


def check_admin_role(user: User):
    """检查管理员权限"""
    if user.role not in (UserRole.SUPER_ADMIN, UserRole.ADMIN):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin permission required"
        )


def get_qrcode_dir() -> Path:
    backend_dir = Path(__file__).resolve().parents[1]
    qrcode_dir = backend_dir / "qrcodes"
    qrcode_dir.mkdir(parents=True, exist_ok=True)
    return qrcode_dir


@router.post("/create", response_model=ProductOut)
async def create_product(
    product_name: str = Form(...),
    category: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    images: List[UploadFile] = File(default=[]),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    request: Request = None,
):
    """创建商品模板并生成农户扫码二维码"""
    check_admin_role(current_user)
    
    # 生成商品编号
    product_code = f"PRD{datetime.utcnow().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:4].upper()}"
    
    # 保存图片
    image_paths = []
    if images:
        image_paths = await save_multiple_files(images, f"products/{product_code}")
    
    # 创建商品
    product = Product(
        product_code=product_code,
        product_name=product_name,
        category=category,
        template_images=json.dumps(image_paths) if image_paths else None,
        description=description,
        current_status=ProductStatus.CREATED,
        created_by=current_user.id
    )
    
    db.add(product)
    db.commit()
    db.refresh(product)
    
    # 生成农户扫码二维码并保存到文件
    import qrcode
    
    base_url = str(request.base_url) if request else None
    farmer_qr_url = build_stage_qr_url(product_code, "farmer", base_url=base_url)
    
    # 创建 qrcodes 目录
    qrcode_dir = get_qrcode_dir()
    
    # 生成二维码
    qr = qrcode.QRCode(version=1, box_size=10, border=4)
    qr.add_data(farmer_qr_url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    
    # 保存二维码
    qr_code_filename = f"{product_code}_farmer.png"
    qr_code_path = qrcode_dir / qr_code_filename
    img.save(qr_code_path)
    
    # 更新商品的二维码路径
    product.current_qr_code = f"qrcodes/{qr_code_filename}"
    db.add(product)
    db.commit()
    
    # 记录管理员创建环节
    admin_stage = TraceStage(
        product_code=product_code,
        stage_type=StageType.ADMIN_CREATE,
        stage_order=0,
        operator_id=current_user.id,
        operator_name=current_user.real_name or current_user.username,
        operator_company=current_user.company_name,
        operator_phone=current_user.contact_phone,
        stage_data=json.dumps({
            "product_name": product_name,
            "category": category,
            "description": description,
            "action": "create_product_template"
        }, ensure_ascii=False),
        images=json.dumps(image_paths) if image_paths else None,
        next_qr_code=str(qr_code_path)
    )
    
    db.add(admin_stage)
    db.commit()
    
    # 记录操作日志
    if request:
        log_operation(
            db, current_user, "create_product", "product", product_code,
            {"product_name": product_name},
            request.client.host if request.client else None
        )
    
    return ProductOut(
        id=product.id,
        product_code=product.product_code,
        product_name=product.product_name,
        category=product.category,
        description=product.description,
        current_status=product.current_status.value,
        template_images=json.loads(product.template_images) if product.template_images else [],
        current_qr_code=product.current_qr_code,
        scan_count=product.scan_count or 0,
        trace_view_count=product.trace_view_count or 0,
        created_at=product.created_at
    )


@router.get("/list", response_model=List[ProductOut])
def list_products(
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """查看商品列表"""
    check_admin_role(current_user)
    
    query = db.query(Product)
    
    if status:
        try:
            status_enum = ProductStatus(status)
            query = query.filter(Product.current_status == status_enum)
        except ValueError:
            pass
    
    products = query.order_by(Product.created_at.desc()).all()
    
    return [
        ProductOut(
            id=p.id,
            product_code=p.product_code,
            product_name=p.product_name,
            category=p.category,
            description=p.description,
            current_status=p.current_status.value,
            template_images=json.loads(p.template_images) if p.template_images else [],
            current_qr_code=p.current_qr_code,
            scan_count=p.scan_count or 0,
            trace_view_count=p.trace_view_count or 0,
            created_at=p.created_at
        )
        for p in products
    ]


@router.get("/{product_code}", response_model=ProductDetailOut)
def get_product_detail(
    product_code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """查看商品详情和完整溯源链"""
    check_admin_role(current_user)
    
    product = db.query(Product).filter(Product.product_code == product_code).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    
    # 获取所有环节
    stages = db.query(TraceStage).filter(
        TraceStage.product_code == product_code
    ).order_by(TraceStage.stage_order).all()
    
    stages_data = []
    for stage in stages:
        stage_dict = {
            "id": stage.id,
            "stage_type": stage.stage_type.value,
            "stage_order": stage.stage_order,
            "operator_name": stage.operator_name,
            "operator_company": stage.operator_company,
            "operator_phone": stage.operator_phone,
            "stage_data": json.loads(stage.stage_data) if stage.stage_data else {},
            "images": json.loads(stage.images) if stage.images else [],
            "block_hash": stage.block_hash,
            "is_on_chain": stage.is_on_chain,
            "created_at": stage.created_at.isoformat()
        }
        stages_data.append(stage_dict)
    
    return ProductDetailOut(
        product=ProductOut(
            id=product.id,
            product_code=product.product_code,
            product_name=product.product_name,
            category=product.category,
            description=product.description,
            current_status=product.current_status.value,
            template_images=json.loads(product.template_images) if product.template_images else [],
            current_qr_code=product.current_qr_code,
            scan_count=product.scan_count or 0,
            trace_view_count=product.trace_view_count or 0,
            created_at=product.created_at
        ),
        stages=stages_data,
        creator_name=product.creator.real_name or product.creator.username
    )


@router.get("/{product_code}/qrcode")
def get_product_qrcode(
    product_code: str,
    db: Session = Depends(get_db),
    request: Request = None,
):
    """获取商品当前阶段的二维码（公开访问）"""
    from fastapi.responses import FileResponse
    from pathlib import Path
    
    product = db.query(Product).filter(Product.product_code == product_code).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    
    # 检查二维码文件是否存在
    if product.current_qr_code:
        qr_file_path = Path(product.current_qr_code)
        if qr_file_path.exists():
            return FileResponse(
                path=str(qr_file_path),
                media_type="image/png",
                filename=qr_file_path.name
            )
    
    # 如果文件不存在，动态生成
    stage_map = {
        ProductStatus.CREATED: "farmer",
        ProductStatus.FARMER_DONE: "logistics",
        ProductStatus.LOGISTICS_DONE: "factory",
        ProductStatus.FACTORY_DONE: "store",
        ProductStatus.STORE_DONE: "consumer"
    }
    
    stage = stage_map.get(product.current_status, "consumer")
    base_url = str(request.base_url) if request else None
    if stage == "consumer":
        qr_url = build_consumer_trace_url(product_code, base_url=base_url)
    else:
        qr_url = build_stage_qr_url(product_code, stage, base_url=base_url)

    return generate_qrcode(qr_url, size=10)


@router.post("/{product_code}/assign")
def assign_product_to_farmer(
    product_code: str,
    payload: ProductAssign,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    request: Request = None,
):
    """下发商品给农户"""
    check_admin_role(current_user)
    
    # 检查商品
    product = db.query(Product).filter(Product.product_code == product_code).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    
    if product.current_status != ProductStatus.CREATED:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Product already assigned or in progress")
    
    # 检查农户
    farmer = db.query(User).filter(User.id == payload.farmer_id, User.role == UserRole.FARMER).first()
    if not farmer:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Farmer not found")
    
    # 下发
    product.assigned_farmer_id = payload.farmer_id
    product.assigned_at = datetime.utcnow()
    db.add(product)
    db.commit()
    
    # 记录日志
    if request:
        log_operation(
            db, current_user, "assign_product", "product", product_code,
            {"farmer_id": payload.farmer_id, "farmer_name": farmer.real_name or farmer.username},
            request.client.host if request.client else None
        )
    
    return {
        "message": "下发成功",
        "product_code": product_code,
        "farmer_name": farmer.real_name or farmer.username
    }
