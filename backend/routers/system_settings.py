from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.models import SystemSetting, User, get_db
from backend.routers.auth import get_current_admin


router = APIRouter(prefix="/api/admin/system-settings", tags=["admin-system-settings"])


class SystemSettingOut(BaseModel):
    system_name: str
    system_subtitle: Optional[str] = None
    company_name: Optional[str] = None
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None
    updated_at: Optional[datetime] = None


class SystemSettingUpdate(BaseModel):
    system_name: str
    system_subtitle: Optional[str] = None
    company_name: Optional[str] = None
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None


def _get_or_create_setting(db: Session) -> SystemSetting:
    setting = db.query(SystemSetting).order_by(SystemSetting.id.asc()).first()
    if setting:
        return setting

    setting = SystemSetting(
        system_name="农产品溯源管理系统",
        system_subtitle="管理员后台",
    )
    db.add(setting)
    db.commit()
    db.refresh(setting)
    return setting


@router.get("", response_model=SystemSettingOut)
def get_system_setting(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    _ = current_admin
    setting = _get_or_create_setting(db)
    return setting


@router.put("", response_model=SystemSettingOut)
def update_system_setting(
    payload: SystemSettingUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    setting = _get_or_create_setting(db)
    setting.system_name = payload.system_name.strip() or "农产品溯源管理系统"
    setting.system_subtitle = (payload.system_subtitle or "").strip() or None
    setting.company_name = (payload.company_name or "").strip() or None
    setting.contact_phone = (payload.contact_phone or "").strip() or None
    setting.contact_email = (payload.contact_email or "").strip() or None
    setting.updated_by = current_admin.id

    db.add(setting)
    db.commit()
    db.refresh(setting)
    return setting
