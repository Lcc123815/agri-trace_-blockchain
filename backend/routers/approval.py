"""
2026-03-12
资料修改审核和入驻审核统一放在这里。
管理员审批通过后才真正改用户资料或创建账号，移动端只能提交申请，不能直接生效。
"""
from __future__ import annotations

from datetime import datetime, timedelta
import json
import secrets
from typing import Optional

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status, Request
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.models import (
    InviteStatus,
    OnboardingApplication,
    OnboardingInvite,
    ReviewStatus,
    User,
    UserProfileChangeRequest,
    UserRole,
    get_db,
)
from backend.routers.auth import get_current_admin_or_above, get_current_user, get_password_hash
from backend.services.file_service import save_upload_file
from backend.services.url_builder import build_onboarding_invite_url


router = APIRouter(prefix="/api", tags=["approval"])


ROLE_LABELS = {
    UserRole.FARMER: "农户",
    UserRole.LOGISTICS: "运输",
    UserRole.FACTORY: "工厂",
    UserRole.STORE: "商店",
    UserRole.ADMIN: "管理员",
    UserRole.SUPER_ADMIN: "超级管理员",
    UserRole.AUDITOR: "审计员",
}


class ProfileChangeCreate(BaseModel):
    real_name: Optional[str] = None
    avatar_url: Optional[str] = None
    company_name: Optional[str] = None
    contact_phone: Optional[str] = None
    reason: Optional[str] = None


class ProfileChangeReview(BaseModel):
    action: str
    comment: Optional[str] = None


class InviteCreate(BaseModel):
    role: str
    department_name: Optional[str] = None
    note: Optional[str] = None
    expires_in_days: int = 7


class ApplicationCreate(BaseModel):
    username: str
    password: str
    real_name: str
    avatar_url: Optional[str] = None
    company_name: str
    contact_phone: str
    qualification_docs: Optional[list[str]] = None


class ApplicationReview(BaseModel):
    action: str
    comment: Optional[str] = None


def _assert_review_action(action: str) -> ReviewStatus:
    if action not in ("approved", "rejected"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid review action")
    return ReviewStatus.APPROVED if action == "approved" else ReviewStatus.REJECTED


@router.post("/profile-change-requests")
def create_profile_change_request(
    payload: ProfileChangeCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not any([payload.real_name, payload.company_name, payload.contact_phone]):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No profile fields to update")

    existing_pending = db.query(UserProfileChangeRequest).filter(
        UserProfileChangeRequest.user_id == current_user.id,
        UserProfileChangeRequest.status == ReviewStatus.PENDING,
    ).first()
    if existing_pending:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="You already have a pending request")

    request_record = UserProfileChangeRequest(
        user_id=current_user.id,
        real_name=(payload.real_name or "").strip() or None,
        avatar_url=(payload.avatar_url or "").strip() or None,
        company_name=(payload.company_name or "").strip() or None,
        contact_phone=(payload.contact_phone or "").strip() or None,
        reason=(payload.reason or "").strip() or None,
    )
    db.add(request_record)
    db.commit()
    db.refresh(request_record)
    return {"message": "资料修改申请已提交", "request_id": request_record.id, "status": request_record.status.value}


@router.get("/profile-change-requests/me")
def list_my_profile_change_requests(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rows = db.query(UserProfileChangeRequest).filter(
        UserProfileChangeRequest.user_id == current_user.id
    ).order_by(UserProfileChangeRequest.created_at.desc()).all()

    return [
        {
            "id": row.id,
            "real_name": row.real_name,
            "avatar_url": row.avatar_url,
            "company_name": row.company_name,
            "contact_phone": row.contact_phone,
            "reason": row.reason,
            "status": row.status.value,
            "review_comment": row.review_comment,
            "created_at": row.created_at,
            "reviewed_at": row.reviewed_at,
        }
        for row in rows
    ]


@router.get("/admin/profile-change-requests")
def list_profile_change_requests(
    status_filter: Optional[str] = None,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_or_above),
):
    query = db.query(UserProfileChangeRequest)
    if status_filter:
        try:
            query = query.filter(UserProfileChangeRequest.status == ReviewStatus(status_filter))
        except ValueError:
            pass
    rows = query.order_by(UserProfileChangeRequest.created_at.desc()).all()
    return [
        {
            "id": row.id,
            "user_id": row.user_id,
            "username": row.applicant.username if row.applicant else "",
            "current_real_name": row.applicant.real_name if row.applicant else None,
            "current_avatar_url": row.applicant.avatar_url if row.applicant else None,
            "current_company_name": row.applicant.company_name if row.applicant else None,
            "current_contact_phone": row.applicant.contact_phone if row.applicant else None,
            "real_name": row.real_name,
            "avatar_url": row.avatar_url,
            "company_name": row.company_name,
            "contact_phone": row.contact_phone,
            "reason": row.reason,
            "status": row.status.value,
            "review_comment": row.review_comment,
            "created_at": row.created_at,
            "reviewed_at": row.reviewed_at,
        }
        for row in rows
    ]


@router.post("/admin/profile-change-requests/{request_id}/review")
def review_profile_change_request(
    request_id: int,
    payload: ProfileChangeReview,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_or_above),
):
    row = db.query(UserProfileChangeRequest).filter(UserProfileChangeRequest.id == request_id).first()
    if not row:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Request not found")
    if row.status != ReviewStatus.PENDING:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Request already reviewed")

    next_status = _assert_review_action(payload.action)
    row.status = next_status
    row.review_comment = (payload.comment or "").strip() or None
    row.reviewed_by = current_admin.id
    row.reviewed_at = datetime.utcnow()

    if next_status == ReviewStatus.APPROVED and row.applicant:
        row.applicant.real_name = row.real_name
        row.applicant.avatar_url = row.avatar_url
        row.applicant.company_name = row.company_name
        row.applicant.contact_phone = row.contact_phone
        db.add(row.applicant)

    db.add(row)
    db.commit()
    return {"message": "审核完成", "status": row.status.value}


@router.post("/profile-change-requests/avatar-upload")
async def upload_profile_change_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    path = await save_upload_file(file, f"avatars/profile-change/{current_user.id}")
    return {"avatar_url": path}


@router.post("/admin/onboarding-invites")
def create_onboarding_invite(
    payload: InviteCreate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_or_above),
    request: Request = None,
):
    try:
        role = UserRole(payload.role)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid role")

    token = secrets.token_urlsafe(24)
    department_name = (payload.department_name or "").strip() or ROLE_LABELS.get(role, role.value)
    invite = OnboardingInvite(
        token=token,
        role=role,
        department_name=department_name,
        note=(payload.note or "").strip() or None,
        expires_at=datetime.utcnow() + timedelta(days=max(payload.expires_in_days, 1)),
        created_by=current_admin.id,
    )
    db.add(invite)
    db.commit()
    db.refresh(invite)
    base_url = str(request.base_url) if request else None
    return {
        "id": invite.id,
        "token": invite.token,
        "role": invite.role.value,
        "department_name": invite.department_name,
        "expires_at": invite.expires_at,
        "invite_url": build_onboarding_invite_url(invite.token, base_url=base_url),
        "status": invite.status.value,
    }


@router.get("/admin/onboarding-invites")
def list_onboarding_invites(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_or_above),
    request: Request = None,
):
    rows = db.query(OnboardingInvite).order_by(OnboardingInvite.created_at.desc()).all()
    base_url = str(request.base_url) if request else None
    return [
        {
            "id": row.id,
            "role": row.role.value,
            "department_name": row.department_name,
            "note": row.note,
            "status": row.status.value,
            "expires_at": row.expires_at,
            "created_at": row.created_at,
            "invite_url": build_onboarding_invite_url(row.token, base_url=base_url),
        }
        for row in rows
    ]


@router.get("/onboarding/invites/{token}")
def get_onboarding_invite(token: str, db: Session = Depends(get_db)):
    invite = db.query(OnboardingInvite).filter(OnboardingInvite.token == token).first()
    if not invite:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invite not found")
    if invite.status != InviteStatus.ACTIVE:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invite is not active")
    if invite.expires_at and invite.expires_at < datetime.utcnow():
        invite.status = InviteStatus.EXPIRED
        db.add(invite)
        db.commit()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invite has expired")
    return {
        "role": invite.role.value,
        "department_name": invite.department_name,
        "note": invite.note,
        "expires_at": invite.expires_at,
    }


@router.post("/onboarding/invites/{token}/apply")
def create_onboarding_application(token: str, payload: ApplicationCreate, db: Session = Depends(get_db)):
    invite = db.query(OnboardingInvite).filter(OnboardingInvite.token == token).first()
    if not invite:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invite not found")
    if invite.status != InviteStatus.ACTIVE:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invite is not active")
    if invite.expires_at and invite.expires_at < datetime.utcnow():
        invite.status = InviteStatus.EXPIRED
        db.add(invite)
        db.commit()
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invite has expired")

    existing_user = db.query(User).filter(User.username == payload.username).first()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists")
    existing_application = db.query(OnboardingApplication).filter(OnboardingApplication.username == payload.username).first()
    if existing_application:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already applied")

    application = OnboardingApplication(
        invite_id=invite.id,
        username=payload.username.strip(),
        password_hash=get_password_hash(payload.password),
        real_name=payload.real_name.strip(),
        avatar_url=(payload.avatar_url or "").strip() or None,
        company_name=payload.company_name.strip(),
        contact_phone=payload.contact_phone.strip(),
        qualification_docs=json.dumps(payload.qualification_docs or [], ensure_ascii=False),
    )
    db.add(application)
    db.commit()
    db.refresh(application)
    return {"message": "入驻申请已提交，等待管理员审核", "application_id": application.id}


@router.get("/admin/onboarding-applications")
def list_onboarding_applications(
    status_filter: Optional[str] = None,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_or_above),
):
    query = db.query(OnboardingApplication)
    if status_filter:
        try:
            query = query.filter(OnboardingApplication.status == ReviewStatus(status_filter))
        except ValueError:
            pass
    rows = query.order_by(OnboardingApplication.created_at.desc()).all()
    return [
        {
            "id": row.id,
            "username": row.username,
            "real_name": row.real_name,
            "avatar_url": row.avatar_url,
            "company_name": row.company_name,
            "contact_phone": row.contact_phone,
            "role": row.invite.role.value if row.invite else None,
            "department_name": row.invite.department_name if row.invite else None,
            "qualification_docs": json.loads(row.qualification_docs) if row.qualification_docs else [],
            "status": row.status.value,
            "review_comment": row.review_comment,
            "created_at": row.created_at,
        }
        for row in rows
    ]


@router.post("/admin/onboarding-applications/{application_id}/review")
def review_onboarding_application(
    application_id: int,
    payload: ApplicationReview,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin_or_above),
):
    application = db.query(OnboardingApplication).filter(OnboardingApplication.id == application_id).first()
    if not application:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Application not found")
    if application.status != ReviewStatus.PENDING:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Application already reviewed")

    next_status = _assert_review_action(payload.action)
    application.status = next_status
    application.review_comment = (payload.comment or "").strip() or None
    application.reviewed_by = current_admin.id
    application.reviewed_at = datetime.utcnow()

    if next_status == ReviewStatus.APPROVED:
        if db.query(User).filter(User.username == application.username).first():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists")
        invite = application.invite
        user = User(
            username=application.username,
            password_hash=application.password_hash,
            role=invite.role if invite else UserRole.FARMER,
            real_name=application.real_name,
            avatar_url=application.avatar_url,
            company_name=application.company_name,
            contact_phone=application.contact_phone,
            qualification_docs=application.qualification_docs,
            is_active=True,
        )
        db.add(user)
        if invite:
            invite.status = InviteStatus.USED
            db.add(invite)

    db.add(application)
    db.commit()
    return {"message": "审核完成", "status": application.status.value}


@router.post("/onboarding/invites/{token}/avatar-upload")
async def upload_onboarding_avatar(token: str, file: UploadFile = File(...), db: Session = Depends(get_db)):
    invite = db.query(OnboardingInvite).filter(OnboardingInvite.token == token).first()
    if not invite:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invite not found")
    if invite.status != InviteStatus.ACTIVE:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invite is not active")
    path = await save_upload_file(file, f"avatars/onboarding/{invite.id}")
    return {"avatar_url": path}
