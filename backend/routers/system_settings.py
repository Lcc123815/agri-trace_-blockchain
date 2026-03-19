from datetime import datetime
from typing import Optional, List
import json
from urllib import request as urllib_request
from urllib.error import HTTPError, URLError
import socket

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.models import Product, SystemSetting, TraceStage, User, get_db
from backend.routers.auth import get_current_admin
from backend.services.file_service import save_upload_file


router = APIRouter(prefix="/api/admin/system-settings", tags=["admin-system-settings"])


class SystemSettingOut(BaseModel):
    system_name: str
    system_subtitle: Optional[str] = None
    system_logo_url: Optional[str] = None
    company_name: Optional[str] = None
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None
    service_model_name: Optional[str] = None
    service_model_provider: Optional[str] = None
    service_model_base_url: Optional[str] = None
    service_model_api_key: Optional[str] = None
    service_knowledge_base: Optional[str] = None
    updated_at: Optional[datetime] = None


class PublicSystemSettingOut(BaseModel):
    system_name: str
    system_subtitle: Optional[str] = None
    system_logo_url: Optional[str] = None
    company_name: Optional[str] = None
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None


class SystemSettingUpdate(BaseModel):
    system_name: str
    system_subtitle: Optional[str] = None
    system_logo_url: Optional[str] = None
    company_name: Optional[str] = None
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None
    service_model_name: Optional[str] = None
    service_model_provider: Optional[str] = None
    service_model_base_url: Optional[str] = None
    service_model_api_key: Optional[str] = None
    service_knowledge_base: Optional[str] = None


class ServiceChatTestIn(BaseModel):
    message: str
    history: Optional[List[dict]] = None
    product_id: Optional[int] = None
    product_code: Optional[str] = None


def _get_or_create_setting(db: Session) -> SystemSetting:
    setting = db.query(SystemSetting).order_by(SystemSetting.id.asc()).first()
    if setting:
        return setting

    setting = SystemSetting(
        system_name="农产品溯源管理系统",
        system_subtitle="管理员后台",
        service_model_name="aiQwen/Qwen3-VL-235B-A22B-Thinking",
        service_model_provider="Qwen",
    )
    db.add(setting)
    db.commit()
    db.refresh(setting)
    return setting


@router.get("/public", response_model=PublicSystemSettingOut)
def get_public_system_setting(db: Session = Depends(get_db)):
    """
    2026-03-19
    登录页和公共页也要展示系统名称与 Logo，
    这里单独放一个无鉴权读取接口，只暴露展示层需要的系统配置。
    不把管理员私有的 AI 配置依赖绑进公共页面，避免登录前就 401。
    """
    setting = _get_or_create_setting(db)
    return setting


def _build_product_context(db: Session, product_id: Optional[int], product_code: Optional[str]) -> str:
    product = None
    if product_id:
        product = db.query(Product).filter(Product.id == product_id).first()
    if not product and product_code:
        product = db.query(Product).filter(Product.product_code == product_code.strip()).first()
    if not product:
        return "当前未提供可匹配的商品上下文。"

    stages = db.query(TraceStage).filter(
        TraceStage.product_code == product.product_code
    ).order_by(TraceStage.stage_order.asc(), TraceStage.created_at.asc()).all()

    stage_lines = []
    for stage in stages:
        try:
            stage_data = json.loads(stage.stage_data) if stage.stage_data else {}
        except Exception:
            stage_data = {}
        brief_data = "；".join(
            f"{key}: {value}"
            for key, value in list(stage_data.items())[:6]
            if value not in (None, "", "null", "undefined")
        ) or "暂无补充字段"
        stage_lines.append(
            f"- 环节: {stage.stage_type.value}；操作人: {stage.operator_name or '未知'}；"
            f"单位: {stage.operator_company or '未填写'}；时间: {stage.created_at.isoformat()}；"
            f"数据: {brief_data}"
        )

    return (
        f"当前商品资料如下：\n"
        f"- 商品ID: {product.id}\n"
        f"- 商品编号: {product.product_code}\n"
        f"- 商品名称: {product.product_name}\n"
        f"- 类别: {product.category or '未填写'}\n"
        f"- 描述: {product.description or '未填写'}\n"
        f"- 当前状态: {product.current_status.value}\n"
        f"- 扫码次数: {product.scan_count or 0}\n"
        f"- 查看次数: {product.trace_view_count or 0}\n"
        f"- 流转环节:\n{chr(10).join(stage_lines) if stage_lines else '- 暂无环节记录'}"
    )


def _request_service_chat(
    setting: SystemSetting,
    user_message: str,
    history: Optional[List[dict]] = None,
    product_context: Optional[str] = None,
):
    base_url = (setting.service_model_base_url or "").strip()
    api_key = (setting.service_model_api_key or "").strip()
    model_name = (setting.service_model_name or "").strip()

    if not user_message:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="测试消息不能为空")
    if not base_url:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="请先配置模型地址")
    if not api_key:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="请先配置接口密钥")
    if not model_name:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="请先配置模型名称")

    endpoint = f"{base_url.rstrip('/')}/chat/completions"
    system_prompt = (
        "你是农产品溯源平台的在线客服。"
        "你的语气要客气、温柔、耐心，像认真接待用户的人工客服。"
        "请优先依据下面的知识库配置和商品上下文回答，不要编造系统里没有的规则。"
        "如果用户问的是当前商品，就先结合当前商品资料解释；如果资料里没有，就明确说暂时查不到。"
        "回答尽量简洁、好懂，并给出明确下一步建议。\n\n"
        f"知识库配置：\n{(setting.service_knowledge_base or '').strip() or '未配置知识库内容'}"
        f"\n\n商品上下文：\n{(product_context or '').strip() or '当前没有可用的商品上下文'}"
    )
    messages = [{"role": "system", "content": system_prompt}]
    for item in (history or [])[-8:]:
        role = str(item.get("role", "")).strip()
        content = str(item.get("content", "")).strip()
        if role not in {"user", "assistant"} or not content:
            continue
        messages.append({"role": role, "content": content})
    messages.append({"role": "user", "content": user_message})

    body = {
        "model": model_name,
        "messages": messages,
        "temperature": 0.2,
    }

    req = urllib_request.Request(
        endpoint,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )

    try:
        with urllib_request.urlopen(req, timeout=60) as resp:
            result = json.loads(resp.read().decode("utf-8"))
    except HTTPError as error:
        raw = error.read().decode("utf-8", errors="ignore")
        try:
            parsed = json.loads(raw)
            detail = parsed.get("error", {}).get("message") or parsed.get("message") or raw
        except Exception:
            detail = raw or f"模型服务请求失败 ({error.code})"
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=detail)
    except URLError as error:
        if isinstance(getattr(error, "reason", None), socket.timeout):
            raise HTTPException(status_code=status.HTTP_504_GATEWAY_TIMEOUT, detail="模型响应超时，请稍后重试，或换一个更快的模型")
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"模型服务连接失败：{error.reason}")
    except socket.timeout:
        raise HTTPException(status_code=status.HTTP_504_GATEWAY_TIMEOUT, detail="模型响应超时，请稍后重试，或换一个更快的模型")
    except Exception as error:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=f"模型服务调用失败：{error}")

    reply = ""
    choices = result.get("choices") or []
    if choices:
        reply = (
            choices[0].get("message", {}).get("content")
            or choices[0].get("delta", {}).get("content")
            or ""
        )

    return {
        "model": model_name,
        "reply": reply.strip() or "模型已返回，但未提取到文本内容",
        "raw": result,
    }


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
    setting.system_logo_url = (payload.system_logo_url or "").strip() or None
    setting.company_name = (payload.company_name or "").strip() or None
    setting.contact_phone = (payload.contact_phone or "").strip() or None
    setting.contact_email = (payload.contact_email or "").strip() or None
    setting.service_model_name = (payload.service_model_name or "").strip() or None
    setting.service_model_provider = (payload.service_model_provider or "").strip() or None
    setting.service_model_base_url = (payload.service_model_base_url or "").strip() or None
    setting.service_model_api_key = (payload.service_model_api_key or "").strip() or None
    setting.service_knowledge_base = (payload.service_knowledge_base or "").strip() or None
    setting.updated_by = current_admin.id

    db.add(setting)
    db.commit()
    db.refresh(setting)
    return setting


@router.post("/logo")
async def upload_system_logo(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    """
    2026-03-19
    系统 Logo 需要在登录页和后台壳子里直接复用，所以单独提供上传接口。
    这里只改系统配置里的 logo 路径，不混进普通表单保存，避免每次保存基础信息都重复传文件。
    """
    setting = _get_or_create_setting(db)
    logo_path = await save_upload_file(file, "logos/system")
    setting.system_logo_url = logo_path
    setting.updated_by = current_admin.id
    db.add(setting)
    db.commit()
    db.refresh(setting)
    return {"system_logo_url": setting.system_logo_url}


@router.post("/test-chat")
def test_service_chat(
    payload: ServiceChatTestIn,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    """
    2026-03-15
    后台这里需要一个最小可用的测试入口，方便管理员一边调模型和知识库，一边验证配置是否能真正打通。
    这里只做单轮测试，不做会话存储，避免把后端先做复杂。
    """
    _ = current_admin
    setting = _get_or_create_setting(db)
    product_context = _build_product_context(db, payload.product_id, payload.product_code)
    return _request_service_chat(setting, payload.message.strip(), payload.history, product_context)


@router.post("/public-chat")
def public_service_chat(
    payload: ServiceChatTestIn,
    db: Session = Depends(get_db),
):
    """
    2026-03-15
    H5 溯源页需要一个无需管理员登录就能调用的客服入口。
    这里只开放单轮问答，且只读取后台已经保存好的模型和知识库配置。
    """
    setting = _get_or_create_setting(db)
    product_context = _build_product_context(db, payload.product_id, payload.product_code)
    return _request_service_chat(setting, payload.message.strip(), payload.history, product_context)
