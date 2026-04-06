"""
区块链验证工具实现
"""

import json
import hashlib
from sqlalchemy.orm import Session

from backend.models import BlockchainBlock


def blockchain_verify_impl(db: Session, product_code: str) -> str:
    """
    验证区块链完整性

    Args:
        db: SQLAlchemy Session
        product_code: 商品编号

    Returns:
        JSON 格式的验证结果字符串
    """
    if not product_code:
        return json.dumps({"error": "商品编号不能为空"}, ensure_ascii=False)

    blocks = (
        db.query(BlockchainBlock)
        .filter(BlockchainBlock.product_code == product_code.strip())
        .order_by(BlockchainBlock.block_index.asc())
        .all()
    )

    if not blocks:
        return json.dumps(
            {
                "product_code": product_code,
                "verified": False,
                "message": f"商品 {product_code} 暂无区块链记录",
            },
            ensure_ascii=False,
        )

    issues = []

    for i, block in enumerate(blocks):
        # 检查第一个区块的 previous_hash
        if i == 0:
            expected_previous = "0" * 64
            if block.previous_hash != expected_previous:
                issues.append(
                    {
                        "block_index": block.block_index,
                        "issue": "第一个区块的 previous_hash 应为64个零",
                        "expected": expected_previous,
                        "actual": block.previous_hash,
                    }
                )
        else:
            # 检查哈希链条连续性
            if block.previous_hash != blocks[i - 1].hash:
                issues.append(
                    {
                        "block_index": block.block_index,
                        "issue": "previous_hash 与前一区块哈希不匹配",
                        "expected": blocks[i - 1].hash,
                        "actual": block.previous_hash,
                    }
                )

        # 重新计算哈希验证数据完整性
        if block.data:
            try:
                block_data = json.loads(block.data)
                block_string = f"{block.block_index}{block.previous_hash}{json.dumps(block_data, sort_keys=True)}"
                computed_hash = hashlib.sha256(block_string.encode()).hexdigest()

                if computed_hash != block.hash:
                    issues.append(
                        {
                            "block_index": block.block_index,
                            "issue": "区块哈希不匹配，数据可能被篡改",
                            "stored_hash": block.hash,
                            "computed_hash": computed_hash,
                        }
                    )
            except json.JSONDecodeError:
                issues.append(
                    {
                        "block_index": block.block_index,
                        "issue": "区块数据无法解析",
                    }
                )

    # 构建验证结果
    if issues:
        return json.dumps(
            {
                "product_code": product_code,
                "verified": False,
                "total_blocks": len(blocks),
                "issues_count": len(issues),
                "issues": issues,
                "message": f"区块链验证失败，发现 {len(issues)} 个问题",
            },
            ensure_ascii=False,
        )

    return json.dumps(
        {
            "product_code": product_code,
            "verified": True,
            "total_blocks": len(blocks),
            "message": "区块链验证通过，哈希链条连续，数据未被篡改",
            "chain_info": {
                "first_block_hash": blocks[0].hash if blocks else None,
                "last_block_hash": blocks[-1].hash if blocks else None,
            },
        },
        ensure_ascii=False,
    )
