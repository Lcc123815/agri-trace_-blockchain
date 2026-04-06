"""
用户查询工具实现
"""

import json
from sqlalchemy.orm import Session

from backend.models import User, UserRole


def user_query_impl(
    db: Session, user_id: int = None, username: str = None, role: str = None
) -> str:
    """
    查询用户信息

    Args:
        db: SQLAlchemy Session
        user_id: 用户ID
        username: 用户名
        role: 用户角色

    Returns:
        JSON 格式的用户信息字符串
    """
    query = db.query(User)

    # 按条件筛选
    if user_id:
        query = query.filter(User.id == user_id)

    if username:
        query = query.filter(User.username.contains(username.strip()))

    if role:
        try:
            role_enum = UserRole(role.strip())
            query = query.filter(User.role == role_enum)
        except ValueError:
            return json.dumps(
                {
                    "error": f"无效的角色值: {role}",
                    "valid_values": [r.value for r in UserRole],
                },
                ensure_ascii=False,
            )

    users = query.limit(10).all()

    if not users:
        return json.dumps(
            {"message": "未找到符合条件的用户", "count": 0}, ensure_ascii=False
        )

    result = [
        {
            "user_id": u.id,
            "username": u.username,
            "real_name": u.real_name or "未填写",
            "role": u.role.value,
            "role_label": _get_role_label(u.role.value),
            "company_name": u.company_name or "未填写",
            "contact_phone": u.contact_phone or "未填写",
            "is_active": u.is_active,
            "created_at": u.created_at.isoformat() if u.created_at else None,
        }
        for u in users
    ]

    return json.dumps({"count": len(result), "users": result}, ensure_ascii=False)


def _get_role_label(role: str) -> str:
    """获取角色的中文标签"""
    labels = {
        "super_admin": "超级管理员",
        "admin": "管理员",
        "farmer": "农户",
        "logistics": "运输方",
        "factory": "工厂",
        "store": "商店",
        "auditor": "审计员",
    }
    return labels.get(role, role)
