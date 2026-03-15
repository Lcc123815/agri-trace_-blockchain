import json
from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.models import BlockchainBlock, Product, TraceStage, User, get_db
from backend.routers.auth import get_current_admin


router = APIRouter(prefix="/api/admin/blockchain", tags=["admin-blockchain"])


@router.get("/overview")
def get_blockchain_overview(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    _ = current_admin
    blocks = db.query(BlockchainBlock).order_by(BlockchainBlock.block_index.desc()).limit(60).all()
    products = db.query(Product).order_by(Product.created_at.desc()).limit(12).all()
    stages = db.query(TraceStage).order_by(TraceStage.created_at.desc()).limit(24).all()
    chain_products = db.query(Product).order_by(Product.updated_at.desc()).limit(12).all()

    product_chains = []
    for product in chain_products:
        product_stages = (
            db.query(TraceStage)
            .filter(TraceStage.product_code == product.product_code)
            .order_by(TraceStage.created_at.asc())
            .all()
        )
        product_chains.append(
            {
                "product_code": product.product_code,
                "product_name": product.product_name,
                "category": product.category,
                "current_status": product.current_status.value,
                "scan_count": product.scan_count or 0,
                "trace_view_count": product.trace_view_count or 0,
                "stages": [
                    {
                        "id": stage.id,
                        "stage_type": stage.stage_type.value,
                        "operator_name": stage.operator_name,
                        "operator_company": stage.operator_company,
                        "created_at": stage.created_at.isoformat(),
                        "block_hash": stage.block_hash,
                        "next_qr_code": stage.next_qr_code,
                    }
                    for stage in product_stages
                ],
            }
        )

    return {
        "summary": {
            "block_count": db.query(BlockchainBlock).count(),
            "product_count": db.query(Product).count(),
            "stage_count": db.query(TraceStage).count(),
            "scan_count": sum((product.scan_count or 0) for product in db.query(Product).all()),
            "trace_view_count": sum((product.trace_view_count or 0) for product in db.query(Product).all()),
        },
        "blocks": [
            {
                "id": block.id,
                "block_index": block.block_index,
                "product_code": block.product_code,
                "stage_type": block.stage_type,
                "timestamp": block.timestamp.isoformat(),
                "hash": block.hash,
                "previous_hash": block.previous_hash,
                "data": json.loads(block.data) if block.data else {},
            }
            for block in blocks
        ],
        "products": [
            {
                "product_code": product.product_code,
                "product_name": product.product_name,
                "current_status": product.current_status.value,
                "scan_count": product.scan_count or 0,
                "trace_view_count": product.trace_view_count or 0,
            }
            for product in products
        ],
        "recent_stages": [
            {
                "id": stage.id,
                "product_code": stage.product_code,
                "stage_type": stage.stage_type.value,
                "operator_name": stage.operator_name,
                "created_at": stage.created_at.isoformat(),
                "block_hash": stage.block_hash,
            }
            for stage in stages
        ],
        "product_chains": product_chains,
    }
