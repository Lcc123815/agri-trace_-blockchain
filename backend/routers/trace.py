"""
溯源链接口 - 扫码和提交
"""
from typing import Optional, List
from datetime import datetime
import json
import hashlib
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request as UrlRequest, urlopen

from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile, File, Form, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.models import (
    Product, TraceStage, StageType, ProductStatus, User, UserRole, 
    BlockchainBlock, get_db
)
from backend.routers.auth import get_current_user
from backend.services.file_service import save_multiple_files
from backend.services.logger_service import log_operation
from backend.services.qrcode_service import get_qr_logo_url, save_qrcode_png
from backend.services.url_builder import build_stage_qr_url, build_consumer_trace_url


router = APIRouter(prefix="/api/trace", tags=["trace"])


class ScanResponse(BaseModel):
    """扫码响应"""
    product_id: int
    product_code: str
    product_name: str
    category: Optional[str] = None
    description: Optional[str] = None
    template_images: List[str] = []
    current_status: str
    expected_stage: str
    scan_count: int = 0
    trace_view_count: int = 0
    upstream_stages: List[dict] = []


class FarmerSubmit(BaseModel):
    """农户提交数据"""
    product_code: str
    planting_location: str
    planting_date: str
    planting_method: Optional[str] = None
    planting_area: Optional[str] = None
    estimated_yield: Optional[str] = None
    fertilizer: Optional[str] = None
    remarks: Optional[str] = None


class LogisticsSubmit(BaseModel):
    """运输方提交数据"""
    product_code: str
    vehicle_info: str
    driver_name: str
    departure_time: str
    estimated_arrival: str
    transport_temp: Optional[str] = None


class FactorySubmit(BaseModel):
    """工厂提交数据"""
    product_code: str
    process_method: str
    process_time: str
    quality_report: str


class StoreSubmit(BaseModel):
    """商店提交数据"""
    product_code: str
    storage_time: str
    shelf_location: Optional[str] = None
    sale_price: Optional[str] = None


class ScanAcknowledgeResponse(BaseModel):
    """下游角色扫码确认响应"""
    product_code: str
    current_status: str
    message: str


class ReverseGeocodeResponse(BaseModel):
    """经纬度转地址响应"""
    display_name: str
    latitude: float
    longitude: float


def create_block(db: Session, product_code: str, stage_type: str, data: dict) -> BlockchainBlock:
    """创建区块并上链"""
    # 获取最后一个区块
    last_block = db.query(BlockchainBlock).order_by(
        BlockchainBlock.block_index.desc()
    ).first()
    
    new_index = (last_block.block_index + 1) if last_block else 1
    previous_hash = last_block.hash if last_block else "0" * 64
    
    # 创建区块数据
    block_data = {
        "product_code": product_code,
        "stage_type": stage_type,
        "data": data,
        "timestamp": datetime.utcnow().isoformat()
    }
    
    # 计算哈希
    block_string = f"{new_index}{previous_hash}{json.dumps(block_data, sort_keys=True)}"
    block_hash = hashlib.sha256(block_string.encode()).hexdigest()
    
    # 创建区块
    block = BlockchainBlock(
        block_index=new_index,
        timestamp=datetime.utcnow(),
        data=json.dumps(block_data, ensure_ascii=False),
        previous_hash=previous_hash,
        hash=block_hash,
        product_code=product_code,
        stage_type=stage_type
    )
    
    db.add(block)
    db.commit()
    db.refresh(block)
    
    return block


def build_public_file_url(request: Request | None, relative_path: str | None) -> str | None:
    """
    2026-03-12
    扫码接口给移动端和第三方系统用时，最好直接返回可访问的完整资源地址。
    否则前端还要自己判断 uploads/qrcodes 的相对路径并二次拼接，容易漏。
    """
    if not relative_path:
        return None
    if relative_path.startswith(("http://", "https://")):
        return relative_path
    if request is None:
        return relative_path

    normalized_path = relative_path.lstrip("/")
    if normalized_path.startswith("uploads/"):
        return str(request.url_for("uploads", path=normalized_path.removeprefix("uploads/")))
    if normalized_path.startswith("qrcodes/"):
        return str(request.url_for("qrcodes", path=normalized_path.removeprefix("qrcodes/")))
    return str(request.base_url).rstrip("/") + "/" + normalized_path


def build_public_file_urls(request: Request | None, paths: list[str]) -> list[str]:
    return [url for url in (build_public_file_url(request, path) for path in paths) if url]


def get_qrcode_dir() -> Path:
    """
    2026-03-15
    二维码物理目录统一收敛到 backend/qrcodes。
    对外返回的路径仍保持 qrcodes/...（由 app.py 挂载到 /qrcodes）。
    """
    backend_dir = Path(__file__).resolve().parents[1]
    qrcode_dir = backend_dir / "qrcodes"
    qrcode_dir.mkdir(parents=True, exist_ok=True)
    return qrcode_dir


def _fetch_geocode_json(url: str, timeout: float = 8) -> dict:
    request = UrlRequest(
        url,
        headers={
            "User-Agent": "PromptTraceabilitySystem/1.0",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.6",
        },
    )
    with urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def _reverse_geocode_bigdatacloud(lat: float, lon: float) -> str:
    payload = _fetch_geocode_json(
        "https://api.bigdatacloud.net/data/reverse-geocode-client?"
        + urlencode(
            {"latitude": lat, "longitude": lon, "localityLanguage": "zh-Hans"}
        )
    )
    province = (payload.get("principalSubdivision") or "").strip()
    city = (payload.get("city") or "").strip()
    locality = (payload.get("locality") or "").strip()
    parts = [province, city]
    if locality and locality != city:
        parts.append(locality)
    return " ".join(part for part in parts if part).strip()


def _reverse_geocode_nominatim(lat: float, lon: float) -> str:
    payload = _fetch_geocode_json(
        "https://nominatim.openstreetmap.org/reverse?"
        + urlencode(
            {
                "format": "jsonv2",
                "lat": lat,
                "lon": lon,
                "zoom": 18,
                "addressdetails": 1,
            }
        ),
        timeout=5,
    )
    address = payload.get("address") or {}
    display_name = " ".join(
        [
            address.get("state"),
            address.get("city") or address.get("town") or address.get("county"),
            address.get("suburb") or address.get("village") or address.get("borough"),
            address.get("road") or address.get("neighbourhood"),
            address.get("house_number"),
        ]
    ).strip()
    return display_name or (payload.get("display_name") or "").strip()


@router.get("/reverse-geocode", response_model=ReverseGeocodeResponse)
def reverse_geocode(lat: float, lon: float):
    """
    2026-03-15
    H5 浏览器原生定位通常只能拿到经纬度，普通用户看不懂。
    这里后端代为请求逆地理编码，把坐标转成地名返回给前端。
    修改时注意：
    1. 这是给农户填产地用的轻量兜底，失败时仍要允许前端退回经纬度。
    2. 返回结果优先保证“能看懂”，不要把整段生硬英文原样吐给用户。

    2026-11-20
    OpenStreetMap Nominatim 在本机网络下不可达（连接超时），
    改为优先请求 BigDataCloud（免 key、支持中文），Nominatim 仅作备用。
    两者都失败时仍然返回经纬度文案并保持 200，
    这样前端不会因为一次解析失败就弹出错误提示打断农户填表。
    """
    display_name = ""
    for resolver in (_reverse_geocode_bigdatacloud, _reverse_geocode_nominatim):
        try:
            display_name = resolver(lat, lon)
        except Exception:
            continue
        if display_name:
            break

    if not display_name:
        display_name = f"当前位置 {lat:.6f}, {lon:.6f}"

    return ReverseGeocodeResponse(
        display_name=display_name,
        latitude=lat,
        longitude=lon,
    )


@router.get("/scan/{product_code}", response_model=ScanResponse)
def scan_product(
    product_code: str,
    stage: Optional[str] = None,
    request: Request = None,
    db: Session = Depends(get_db),
):
    """扫码获取商品信息（公开接口）"""
    product = db.query(Product).filter(Product.product_code == product_code).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    if stage:
        product.scan_count = (product.scan_count or 0) + 1
    else:
        product.trace_view_count = (product.trace_view_count or 0) + 1
    db.add(product)
    db.commit()
    db.refresh(product)
    
    # 获取已完成的上游环节
    stages = db.query(TraceStage).filter(
        TraceStage.product_code == product_code
    ).order_by(TraceStage.stage_order).all()
    
    upstream_stages = []
    for s in stages:
        stage_images = json.loads(s.images) if s.images else []
        upstream_stages.append({
            "stage_type": s.stage_type.value,
            "stage_type_label": {
                StageType.ADMIN_CREATE.value: "管理员",
                StageType.FARMER.value: "农户",
                StageType.LOGISTICS.value: "运输",
                StageType.FACTORY.value: "工厂",
                StageType.STORE.value: "商店",
            }.get(s.stage_type.value, s.stage_type.value),
            "operator_id": s.operator_id,
            "operator_name": s.operator_name,
            "operator_avatar_url": s.operator.avatar_url if s.operator else None,
            "operator_avatar_full_url": build_public_file_url(request, s.operator.avatar_url if s.operator else None),
            "operator_company": s.operator_company,
            "operator_phone": s.operator_phone,
            "stage_data": json.loads(s.stage_data) if s.stage_data else {},
            "images": stage_images,
            "image_urls": build_public_file_urls(request, stage_images),
            "block_hash": s.block_hash,
            "created_at": s.created_at.isoformat()
        })
    
    # 确定期望的下一个环节
    stage_map = {
        ProductStatus.CREATED: "farmer",
        ProductStatus.FARMER_FILLED: "logistics",
        ProductStatus.FARMER_DONE: "logistics",
        ProductStatus.LOGISTICS_FILLED: "factory",
        ProductStatus.LOGISTICS_DONE: "factory",
        ProductStatus.FACTORY_FILLED: "store",
        ProductStatus.FACTORY_DONE: "store",
        ProductStatus.STORE_DONE: "consumer"
    }
    
    expected_stage = stage_map.get(product.current_status, "completed")
    
    return ScanResponse(
        product_id=product.id,
        product_code=product.product_code,
        product_name=product.product_name,
        category=product.category,
        description=product.description,
        template_images=build_public_file_urls(
            request,
            json.loads(product.template_images) if product.template_images else []
        ),
        current_status=product.current_status.value,
        expected_stage=expected_stage,
        scan_count=product.scan_count or 0,
        trace_view_count=product.trace_view_count or 0,
        upstream_stages=upstream_stages
    )


@router.post("/scan/ack/{product_code}", response_model=ScanAcknowledgeResponse)
def acknowledge_stage_scan(
    product_code: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    request: Request = None,
):
    """由下游角色扫码后确认接单，推进到“已扫描上一环节二维码”状态。"""
    product = db.query(Product).filter(Product.product_code == product_code).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

    transitions = {
        UserRole.LOGISTICS: (ProductStatus.FARMER_FILLED, ProductStatus.FARMER_DONE, "运输方已扫码，当前流转到运输环节"),
        UserRole.FACTORY: (ProductStatus.LOGISTICS_FILLED, ProductStatus.LOGISTICS_DONE, "工厂已扫码，当前流转到加工环节"),
        UserRole.STORE: (ProductStatus.FACTORY_FILLED, ProductStatus.FACTORY_DONE, "商店已扫码，当前流转到商店环节"),
    }

    if current_user.role not in transitions:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Current role cannot acknowledge scan")

    pending_status, scanned_status, message = transitions[current_user.role]

    if product.current_status == scanned_status:
        return ScanAcknowledgeResponse(
            product_code=product.product_code,
            current_status=product.current_status.value,
            message="当前二维码已被下游扫码确认"
        )

    if product.current_status != pending_status:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Product is not waiting for this scan")

    product.current_status = scanned_status
    db.add(product)
    db.commit()
    db.refresh(product)

    if request:
        log_operation(
            db, current_user, "acknowledge_stage_scan", "product", product_code,
            {"from_status": pending_status.value, "to_status": scanned_status.value},
            request.client.host if request.client else None
        )

    return ScanAcknowledgeResponse(
        product_code=product.product_code,
        current_status=product.current_status.value,
        message=message
    )


@router.post("/farmer/submit")
async def farmer_submit(
    product_code: str = Form(...),
    planting_location: str = Form(...),
    planting_date: str = Form(...),
    planting_method: Optional[str] = Form(None),
    planting_area: Optional[str] = Form(None),
    estimated_yield: Optional[str] = Form(None),
    fertilizer: Optional[str] = Form(None),
    remarks: Optional[str] = Form(None),
    images: List[UploadFile] = File(default=[]),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    request: Request = None,
):
    """农户提交种植信息"""
    if current_user.role != UserRole.FARMER:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only farmers can submit")
    
    product = db.query(Product).filter(Product.product_code == product_code).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    
    if product.current_status != ProductStatus.CREATED:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Product is not in correct stage")
    
    # 保存图片
    image_paths = []
    if images:
        image_paths = await save_multiple_files(images, f"farmer/{product_code}")
    
    # 创建农户环节记录
    stage_data = {
        "planting_location": planting_location,
        "planting_date": planting_date,
    }
    
    if planting_method:
        stage_data["planting_method"] = planting_method
    if planting_area:
        stage_data["planting_area"] = planting_area
    if estimated_yield:
        stage_data["estimated_yield"] = estimated_yield
    if fertilizer:
        stage_data["fertilizer"] = fertilizer
    if remarks:
        stage_data["remarks"] = remarks
    
    farmer_stage = TraceStage(
        product_code=product_code,
        stage_type=StageType.FARMER,
        stage_order=1,
        operator_id=current_user.id,
        operator_name=current_user.real_name or current_user.username,
        operator_company=current_user.company_name,
        operator_phone=current_user.contact_phone,
        stage_data=json.dumps(stage_data, ensure_ascii=False),
        images=json.dumps(image_paths) if image_paths else None,
        next_qr_code=f"qrcodes/{product_code}_logistics.png"
    )
    
    db.add(farmer_stage)
    
    # 上链
    block = create_block(db, product_code, "farmer", stage_data)
    farmer_stage.block_hash = block.hash
    farmer_stage.is_on_chain = True
    db.add(farmer_stage)
    
    base_url = str(request.base_url) if request else None
    logistics_qr_url = build_stage_qr_url(product_code, "logistics", base_url=base_url)
    qr_logo_url = get_qr_logo_url(db)
    
    qrcode_dir = get_qrcode_dir()
    qr_code_filename = f"{product_code}_logistics.png"
    qr_code_path = qrcode_dir / qr_code_filename
    save_qrcode_png(logistics_qr_url, qr_code_path, size=10, logo_path=qr_logo_url)
    
    farmer_stage.next_qr_code = f"qrcodes/{qr_code_filename}"
    db.add(farmer_stage)
    
    # 更新商品状态为农户已填写（等待运输扫描）
    product.current_status = ProductStatus.FARMER_FILLED
    product.current_qr_code = farmer_stage.next_qr_code
    db.add(product)
    
    db.commit()
    
    # 记录日志
    if request:
        log_operation(
            db, current_user, "farmer_submit", "product", product_code,
            stage_data, request.client.host if request.client else None
        )
    
    return {
        "message": "提交成功并已上链",
        "block_hash": block.hash,
        "next_qr_code": farmer_stage.next_qr_code
    }


@router.post("/logistics/submit")
async def logistics_submit(
    product_code: str = Form(...),
    vehicle_info: str = Form(...),
    driver_name: str = Form(...),
    driver_phone: str = Form(...),
    departure_time: str = Form(...),
    estimated_arrival: str = Form(...),
    transport_temp: Optional[str] = Form(None),
    transport_distance: Optional[str] = Form(None),
    remarks: Optional[str] = Form(None),
    images: List[UploadFile] = File(default=[]),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    request: Request = None,
):
    """运输方提交物流信息"""
    if current_user.role != UserRole.LOGISTICS:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only logistics can submit")
    
    product = db.query(Product).filter(Product.product_code == product_code).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    
    if product.current_status != ProductStatus.FARMER_DONE:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Product is not in correct stage")
    
    # 保存图片
    image_paths = []
    if images:
        image_paths = await save_multiple_files(images, f"logistics/{product_code}")
    
    # 创建运输环节记录
    stage_data = {
        "vehicle_info": vehicle_info,
        "driver_name": driver_name,
        "driver_phone": driver_phone,
        "departure_time": departure_time,
        "estimated_arrival": estimated_arrival,
    }
    
    if transport_temp:
        stage_data["transport_temp"] = transport_temp
    if transport_distance:
        stage_data["transport_distance"] = transport_distance
    if remarks:
        stage_data["remarks"] = remarks
    
    logistics_stage = TraceStage(
        product_code=product_code,
        stage_type=StageType.LOGISTICS,
        stage_order=2,
        operator_id=current_user.id,
        operator_name=current_user.real_name or current_user.username,
        operator_company=current_user.company_name,
        operator_phone=current_user.contact_phone,
        stage_data=json.dumps(stage_data, ensure_ascii=False),
        images=json.dumps(image_paths) if image_paths else None,
        next_qr_code=f"qrcodes/{product_code}_factory.png"
    )
    
    db.add(logistics_stage)
    
    # 上链
    block = create_block(db, product_code, "logistics", stage_data)
    logistics_stage.block_hash = block.hash
    logistics_stage.is_on_chain = True
    db.add(logistics_stage)
    
    base_url = str(request.base_url) if request else None
    factory_qr_url = build_stage_qr_url(product_code, "factory", base_url=base_url)
    qr_logo_url = get_qr_logo_url(db)
    
    qrcode_dir = get_qrcode_dir()
    qr_code_filename = f"{product_code}_factory.png"
    qr_code_path = qrcode_dir / qr_code_filename
    save_qrcode_png(factory_qr_url, qr_code_path, size=10, logo_path=qr_logo_url)
    
    logistics_stage.next_qr_code = f"qrcodes/{qr_code_filename}"
    db.add(logistics_stage)
    
    # 更新商品状态为运输已填写（等待工厂扫描）
    product.current_status = ProductStatus.LOGISTICS_FILLED
    product.current_qr_code = logistics_stage.next_qr_code
    db.add(product)
    
    db.commit()
    
    # 记录日志
    if request:
        log_operation(
            db, current_user, "logistics_submit", "product", product_code,
            stage_data, request.client.host if request.client else None
        )
    
    return {
        "message": "提交成功并已上链",
        "block_hash": block.hash,
        "next_qr_code": logistics_stage.next_qr_code
    }


@router.post("/factory/submit")
async def factory_submit(
    product_code: str = Form(...),
    process_method: str = Form(...),
    process_time: str = Form(...),
    quality_report: str = Form(...),
    batch_number: Optional[str] = Form(None),
    shelf_life: Optional[str] = Form(None),
    package_spec: Optional[str] = Form(None),
    remarks: Optional[str] = Form(None),
    images: List[UploadFile] = File(default=[]),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    request: Request = None,
):
    """工厂提交加工信息"""
    if current_user.role != UserRole.FACTORY:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only factory can submit")
    
    product = db.query(Product).filter(Product.product_code == product_code).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    
    if product.current_status != ProductStatus.LOGISTICS_DONE:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Product is not in correct stage")
    
    # 保存图片
    image_paths = []
    if images:
        image_paths = await save_multiple_files(images, f"factory/{product_code}")
    
    # 创建工厂环节记录
    stage_data = {
        "process_method": process_method,
        "process_time": process_time,
        "quality_report": quality_report,
    }
    
    if batch_number:
        stage_data["batch_number"] = batch_number
    if shelf_life:
        stage_data["shelf_life"] = shelf_life
    if package_spec:
        stage_data["package_spec"] = package_spec
    if remarks:
        stage_data["remarks"] = remarks
    
    factory_stage = TraceStage(
        product_code=product_code,
        stage_type=StageType.FACTORY,
        stage_order=3,
        operator_id=current_user.id,
        operator_name=current_user.real_name or current_user.username,
        operator_company=current_user.company_name,
        operator_phone=current_user.contact_phone,
        stage_data=json.dumps(stage_data, ensure_ascii=False),
        images=json.dumps(image_paths) if image_paths else None,
        next_qr_code=f"qrcodes/{product_code}_store.png"
    )
    
    db.add(factory_stage)
    
    # 上链
    block = create_block(db, product_code, "factory", stage_data)
    factory_stage.block_hash = block.hash
    factory_stage.is_on_chain = True
    db.add(factory_stage)
    
    base_url = str(request.base_url) if request else None
    store_qr_url = build_stage_qr_url(product_code, "store", base_url=base_url)
    qr_logo_url = get_qr_logo_url(db)
    
    qrcode_dir = get_qrcode_dir()
    qr_code_filename = f"{product_code}_store.png"
    qr_code_path = qrcode_dir / qr_code_filename
    save_qrcode_png(store_qr_url, qr_code_path, size=10, logo_path=qr_logo_url)
    
    factory_stage.next_qr_code = f"qrcodes/{qr_code_filename}"
    db.add(factory_stage)
    
    # 更新商品状态为工厂已填写（等待商店扫描）
    product.current_status = ProductStatus.FACTORY_FILLED
    product.current_qr_code = factory_stage.next_qr_code
    db.add(product)
    
    db.commit()
    
    # 记录日志
    if request:
        log_operation(
            db, current_user, "factory_submit", "product", product_code,
            stage_data, request.client.host if request.client else None
        )
    
    return {
        "message": "提交成功并已上链",
        "block_hash": block.hash,
        "next_qr_code": factory_stage.next_qr_code
    }


@router.post("/store/submit")
async def store_submit(
    product_code: str = Form(...),
    storage_time: str = Form(...),
    shelf_location: Optional[str] = Form(None),
    sale_price: Optional[str] = Form(None),
    stock_quantity: Optional[str] = Form(None),
    storage_condition: Optional[str] = Form(None),
    remarks: Optional[str] = Form(None),
    images: List[UploadFile] = File(default=[]),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    request: Request = None,
):
    """商店提交入库信息"""
    if current_user.role != UserRole.STORE:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only store can submit")
    
    product = db.query(Product).filter(Product.product_code == product_code).first()
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    
    if product.current_status != ProductStatus.FACTORY_DONE:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Product is not in correct stage")
    
    # 保存图片
    image_paths = []
    if images:
        image_paths = await save_multiple_files(images, f"store/{product_code}")
    
    # 创建商店环节记录
    stage_data = {
        "storage_time": storage_time,
    }
    
    if shelf_location:
        stage_data["shelf_location"] = shelf_location
    if sale_price:
        stage_data["sale_price"] = sale_price
    if stock_quantity:
        stage_data["stock_quantity"] = stock_quantity
    if storage_condition:
        stage_data["storage_condition"] = storage_condition
    if remarks:
        stage_data["remarks"] = remarks
    
    store_stage = TraceStage(
        product_code=product_code,
        stage_type=StageType.STORE,
        stage_order=4,
        operator_id=current_user.id,
        operator_name=current_user.real_name or current_user.username,
        operator_company=current_user.company_name,
        operator_phone=current_user.contact_phone,
        stage_data=json.dumps(stage_data, ensure_ascii=False),
        images=json.dumps(image_paths) if image_paths else None,
        next_qr_code=f"qrcodes/{product_code}_consumer.png"
    )
    
    db.add(store_stage)
    
    # 上链
    block = create_block(db, product_code, "store", stage_data)
    store_stage.block_hash = block.hash
    store_stage.is_on_chain = True
    db.add(store_stage)
    
    base_url = str(request.base_url) if request else None
    consumer_qr_url = build_consumer_trace_url(product_code, base_url=base_url)
    qr_logo_url = get_qr_logo_url(db)
    
    qrcode_dir = get_qrcode_dir()
    qr_code_filename = f"{product_code}_consumer.png"
    qr_code_path = qrcode_dir / qr_code_filename
    save_qrcode_png(consumer_qr_url, qr_code_path, size=10, logo_path=qr_logo_url)
    
    store_stage.next_qr_code = f"qrcodes/{qr_code_filename}"
    db.add(store_stage)
    
    # 更新商品状态为完成
    product.current_status = ProductStatus.COMPLETED
    product.current_qr_code = store_stage.next_qr_code
    db.add(product)
    
    db.commit()
    
    # 记录日志
    if request:
        log_operation(
            db, current_user, "store_submit", "product", product_code,
            stage_data, request.client.host if request.client else None
        )
    
    return {
        "message": "提交成功并已上链，溯源链完成",
        "block_hash": block.hash,
        "consumer_qr_code": store_stage.next_qr_code
    }
