"""
商品查询工具实现
"""

import json
from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.models import Product, ProductStatus


def product_lookup_impl(db: Session, product_code: str) -> str:
    """
    查询商品详情

    Args:
        db: SQLAlchemy Session
        product_code: 商品编号

    Returns:
        JSON 格式的商品信息字符串
    """
    if not product_code:
        return json.dumps({"error": "商品编号不能为空"}, ensure_ascii=False)

    product = (
        db.query(Product).filter(Product.product_code == product_code.strip()).first()
    )

    if not product:
        return json.dumps({"error": f"未找到商品: {product_code}"}, ensure_ascii=False)

    result = {
        "product_id": product.id,
        "product_code": product.product_code,
        "product_name": product.product_name,
        "category": product.category or "未填写",
        "description": product.description or "未填写",
        "current_status": product.current_status.value,
        "current_status_label": _get_status_label(product.current_status.value),
        "scan_count": product.scan_count or 0,
        "trace_view_count": product.trace_view_count or 0,
        "created_at": product.created_at.isoformat() if product.created_at else None,
    }

    # 获取创建人信息
    if product.creator:
        result["creator_name"] = product.creator.real_name or product.creator.username

    return json.dumps(result, ensure_ascii=False)


def product_search_impl(
    db: Session, status: str = None, category: str = None, keyword: str = None
) -> str:
    """
    搜索商品列表

    Args:
        db: SQLAlchemy Session
        status: 商品状态筛选
        category: 类别筛选
        keyword: 名称关键词筛选

    Returns:
        JSON 格式的商品列表字符串
    """
    query = db.query(Product)

    # 状态筛选
    if status:
        try:
            status_enum = ProductStatus(status.strip())
            query = query.filter(Product.current_status == status_enum)
        except ValueError:
            return json.dumps(
                {
                    "error": f"无效的状态值: {status}",
                    "valid_values": [s.value for s in ProductStatus],
                },
                ensure_ascii=False,
            )

    # 类别筛选
    if category:
        query = query.filter(Product.category.contains(category.strip()))

    # 关键词筛选
    if keyword:
        query = query.filter(Product.product_name.contains(keyword.strip()))

    products = query.order_by(Product.created_at.desc()).limit(20).all()

    if not products:
        return json.dumps(
            {"message": "未找到符合条件的商品", "count": 0}, ensure_ascii=False
        )

    result = [
        {
            "product_code": p.product_code,
            "product_name": p.product_name,
            "category": p.category or "未填写",
            "current_status": p.current_status.value,
            "current_status_label": _get_status_label(p.current_status.value),
            "scan_count": p.scan_count or 0,
        }
        for p in products
    ]

    return json.dumps({"count": len(result), "products": result}, ensure_ascii=False)


def _get_status_label(status: str) -> str:
    """获取状态的中文标签"""
    labels = {
        "created": "已创建（等待农户填写）",
        "farmer_filled": "农户已填写（等待运输扫码）",
        "farmer_done": "运输已扫码",
        "logistics_filled": "运输已填写（等待工厂扫码）",
        "logistics_done": "工厂已扫码",
        "factory_filled": "工厂已填写（等待商店扫码）",
        "factory_done": "商店已扫码",
        "store_done": "商店已完成入库",
        "completed": "溯源链完成",
    }
    return labels.get(status, status)
