"""
溯源链工具实现
"""

import json
from sqlalchemy.orm import Session

from backend.models import TraceStage


def trace_stages_impl(db: Session, product_code: str) -> str:
    """
    获取商品溯源环节

    Args:
        db: SQLAlchemy Session
        product_code: 商品编号

    Returns:
        JSON 格式的溯源环节列表字符串
    """
    if not product_code:
        return json.dumps({"error": "商品编号不能为空"}, ensure_ascii=False)

    stages = (
        db.query(TraceStage)
        .filter(TraceStage.product_code == product_code.strip())
        .order_by(TraceStage.stage_order.asc(), TraceStage.created_at.asc())
        .all()
    )

    if not stages:
        return json.dumps(
            {"error": f"商品 {product_code} 暂无溯源环节记录"}, ensure_ascii=False
        )

    result = []
    for stage in stages:
        stage_data = {}
        if stage.stage_data:
            try:
                stage_data = json.loads(stage.stage_data)
            except json.JSONDecodeError:
                stage_data = {"raw": stage.stage_data}

        images = []
        if stage.images:
            try:
                images = json.loads(stage.images)
            except json.JSONDecodeError:
                pass

        stage_type_label = _get_stage_type_label(stage.stage_type.value)

        result.append(
            {
                "stage_type": stage.stage_type.value,
                "stage_type_label": stage_type_label,
                "stage_order": stage.stage_order,
                "operator_name": stage.operator_name or "未知",
                "operator_company": stage.operator_company or "未填写",
                "operator_phone": stage.operator_phone or "未填写",
                "stage_data": stage_data,
                "images_count": len(images),
                "block_hash": stage.block_hash,
                "is_on_chain": stage.is_on_chain,
                "created_at": stage.created_at.isoformat()
                if stage.created_at
                else None,
            }
        )

    return json.dumps(
        {
            "product_code": product_code,
            "total_stages": len(result),
            "stages": result,
        },
        ensure_ascii=False,
    )


def _get_stage_type_label(stage_type: str) -> str:
    """获取环节类型的中文标签"""
    labels = {
        "admin_create": "管理员创建",
        "farmer": "农户种植",
        "logistics": "运输物流",
        "factory": "工厂加工",
        "store": "商店入库",
    }
    return labels.get(stage_type, stage_type)
