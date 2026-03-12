"""
用户管理接口
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.models import User, UserRole, get_db
from backend.routers.auth import get_current_user, get_password_hash


router = APIRouter(prefix="/api/admin/users", tags=["admin-users"])


class UserOut(BaseModel):
    id: int
    username: str
    role: str
    real_name: Optional[str] = None
    avatar_url: Optional[str] = None
    company_name: Optional[str] = None
    contact_phone: Optional[str] = None
    is_active: bool
    
    model_config = {"from_attributes": True}


class UserCreate(BaseModel):
    username: str
    password: str
    role: str
    real_name: Optional[str] = None
    company_name: Optional[str] = None
    contact_phone: Optional[str] = None


class UserUpdate(BaseModel):
    real_name: Optional[str] = None
    company_name: Optional[str] = None
    contact_phone: Optional[str] = None
    is_active: Optional[bool] = None


def check_admin_role(user: User):
    """检查管理员权限"""
    if user.role not in (UserRole.SUPER_ADMIN, UserRole.ADMIN):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin permission required"
        )


@router.get("/", response_model=List[UserOut])
def list_users(
    role: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取用户列表"""
    check_admin_role(current_user)
    
    query = db.query(User)
    
    if role:
        try:
            role_enum = UserRole(role)
            query = query.filter(User.role == role_enum)
        except ValueError:
            pass
    
    users = query.order_by(User.created_at.desc()).all()
    
    return [
        UserOut(
            id=u.id,
            username=u.username,
            role=u.role.value,
            real_name=u.real_name,
            avatar_url=u.avatar_url,
            company_name=u.company_name,
            contact_phone=u.contact_phone,
            is_active=u.is_active
        )
        for u in users
    ]


@router.post("/", response_model=UserOut)
def create_user(
    payload: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """创建用户"""
    check_admin_role(current_user)
    
    # 检查用户名是否已存在
    existing = db.query(User).filter(User.username == payload.username).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already exists"
        )
    
    # 验证角色
    try:
        role_enum = UserRole(payload.role)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid role"
        )
    
    # 创建用户
    user = User(
        username=payload.username,
        password_hash=get_password_hash(payload.password),
        role=role_enum,
        real_name=payload.real_name,
        company_name=payload.company_name,
        contact_phone=payload.contact_phone,
        is_active=True
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return UserOut(
        id=user.id,
        username=user.username,
        role=user.role.value,
        real_name=user.real_name,
        avatar_url=user.avatar_url,
        company_name=user.company_name,
        contact_phone=user.contact_phone,
        is_active=user.is_active
    )


@router.put("/{user_id}", response_model=UserOut)
def update_user(
    user_id: int,
    payload: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """更新用户信息"""
    check_admin_role(current_user)
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    
    if payload.real_name is not None:
        user.real_name = payload.real_name
    if payload.company_name is not None:
        user.company_name = payload.company_name
    if payload.contact_phone is not None:
        user.contact_phone = payload.contact_phone
    if payload.is_active is not None:
        user.is_active = payload.is_active
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    return UserOut(
        id=user.id,
        username=user.username,
        role=user.role.value,
        real_name=user.real_name,
        avatar_url=user.avatar_url,
        company_name=user.company_name,
        contact_phone=user.contact_phone,
        is_active=user.is_active
    )


@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """删除用户"""
    check_admin_role(current_user)
    
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete yourself"
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    
    db.delete(user)
    db.commit()
    
    return {"message": "User deleted successfully"}
