from datetime import datetime
from typing import Optional, List
from types import SimpleNamespace
import json

from pathlib import Path

from fastapi import APIRouter, Depends, File, Request, UploadFile
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.models import (
    AISetting,
    FeishuSetting,
    Product,
    SystemSetting,
    TraceStage,
    User,
    get_db,
)
from backend.routers.auth import get_current_admin
from backend.services.file_service import save_upload_file
from backend.services.agent_service import run_agent
from backend.services.feishu_webhook import FeishuWebhookService, FeishuWebhookError
from backend.services.qrcode_service import get_qr_logo_url, save_qrcode_png
from backend.services.url_builder import build_consumer_trace_url, build_stage_qr_url


router = APIRouter(prefix="/api/admin/system-settings", tags=["admin-system-settings"])


class SystemSettingOut(BaseModel):
    system_name: str
    system_subtitle: Optional[str] = None
    system_logo_url: Optional[str] = None
    qr_logo_url: Optional[str] = None
    company_name: Optional[str] = None
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None
    updated_at: Optional[datetime] = None


class PublicSystemSettingOut(BaseModel):
    system_name: str
    system_subtitle: Optional[str] = None
    system_logo_url: Optional[str] = None
    qr_logo_url: Optional[str] = None
    company_name: Optional[str] = None
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None


class SystemSettingUpdate(BaseModel):
    system_name: str
    system_subtitle: Optional[str] = None
    system_logo_url: Optional[str] = None
    qr_logo_url: Optional[str] = None
    company_name: Optional[str] = None
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None


class AISettingOut(BaseModel):
    service_model_name: Optional[str] = None
    service_model_provider: Optional[str] = None
    service_model_base_url: Optional[str] = None
    service_model_api_key: Optional[str] = None
    service_knowledge_base: Optional[str] = None
    updated_at: Optional[datetime] = None


class AISettingUpdate(BaseModel):
    service_model_name: Optional[str] = None
    service_model_provider: Optional[str] = None
    service_model_base_url: Optional[str] = None
    service_model_api_key: Optional[str] = None
    service_knowledge_base: Optional[str] = None


class FeishuSettingOut(BaseModel):
    feishu_webhook_url: Optional[str] = None
    feishu_webhook_secret: Optional[str] = None
    feishu_push_enabled: bool = False
    # 飞书渠道配置
    feishu_app_id: Optional[str] = None
    feishu_app_secret: Optional[str] = None
    feishu_channel_enabled: bool = False
    updated_at: Optional[datetime] = None


class FeishuSettingUpdate(BaseModel):
    feishu_webhook_url: Optional[str] = None
    feishu_webhook_secret: Optional[str] = None
    feishu_push_enabled: Optional[bool] = False
    # 飞书渠道配置
    feishu_app_id: Optional[str] = None
    feishu_app_secret: Optional[str] = None
    feishu_channel_enabled: Optional[bool] = False


class ServiceChatTestIn(BaseModel):
    message: str
    history: Optional[List[dict]] = None
    product_id: Optional[int] = None
    product_code: Optional[str] = None


class AgentChatResponse(BaseModel):
    model: Optional[str] = None
    reply: str
    tool_calls: Optional[List[dict]] = None
    error: Optional[str] = None


class FeishuPushResponse(BaseModel):
    success: bool
    message: str
    data: Optional[dict] = None


class QRCodeRebuildResponse(BaseModel):
    success: bool
    message: str
    product_count: int
    file_count: int


# ========== 辅助函数 ==========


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


def _get_or_create_ai_setting(db: Session) -> AISetting:
    legacy = _get_or_create_setting(db)
    setting = db.query(AISetting).order_by(AISetting.id.asc()).first()
    if not setting:
        setting = AISetting(
            service_model_name=legacy.service_model_name
            or "aiQwen/Qwen3-VL-235B-A22B-Thinking",
            service_model_provider=legacy.service_model_provider or "Qwen",
            service_model_base_url=legacy.service_model_base_url,
            service_model_api_key=legacy.service_model_api_key,
            service_knowledge_base=legacy.service_knowledge_base,
            updated_by=legacy.updated_by,
        )
        db.add(setting)
        db.commit()
        db.refresh(setting)
        return setting

    changed = False
    if not setting.service_model_name and legacy.service_model_name:
        setting.service_model_name = legacy.service_model_name
        changed = True
    if not setting.service_model_provider and legacy.service_model_provider:
        setting.service_model_provider = legacy.service_model_provider
        changed = True
    if not setting.service_model_base_url and legacy.service_model_base_url:
        setting.service_model_base_url = legacy.service_model_base_url
        changed = True
    if not setting.service_model_api_key and legacy.service_model_api_key:
        setting.service_model_api_key = legacy.service_model_api_key
        changed = True
    if not setting.service_knowledge_base and legacy.service_knowledge_base:
        setting.service_knowledge_base = legacy.service_knowledge_base
        changed = True
    if changed:
        setting.updated_by = setting.updated_by or legacy.updated_by
        db.add(setting)
        db.commit()
        db.refresh(setting)
    return setting


def _get_or_create_feishu_setting(db: Session) -> FeishuSetting:
    """获取或创建飞书 Webhook 配置"""
    legacy = _get_or_create_setting(db)
    setting = db.query(FeishuSetting).order_by(FeishuSetting.id.asc()).first()
    if not setting:
        setting = FeishuSetting(
            webhook_url=legacy.feishu_webhook_url,
            webhook_secret=legacy.feishu_webhook_secret,
            push_enabled=bool(legacy.feishu_push_enabled),
            updated_by=legacy.updated_by,
        )
        db.add(setting)
        db.commit()
        db.refresh(setting)
        return setting

    changed = False
    if not setting.webhook_url and legacy.feishu_webhook_url:
        setting.webhook_url = legacy.feishu_webhook_url
        changed = True
    if not setting.webhook_secret and legacy.feishu_webhook_secret:
        setting.webhook_secret = legacy.feishu_webhook_secret
        changed = True
    if not setting.push_enabled and legacy.feishu_push_enabled:
        setting.push_enabled = bool(legacy.feishu_push_enabled)
        changed = True
    if changed:
        setting.updated_by = setting.updated_by or legacy.updated_by
        db.add(setting)
        db.commit()
        db.refresh(setting)
    return setting


def _build_runtime_setting(db: Session):
    base = _get_or_create_setting(db)
    ai = _get_or_create_ai_setting(db)
    return SimpleNamespace(
        system_name=base.system_name,
        system_subtitle=base.system_subtitle,
        system_logo_url=base.system_logo_url,
        qr_logo_url=base.qr_logo_url,
        company_name=base.company_name,
        contact_phone=base.contact_phone,
        contact_email=base.contact_email,
        service_model_name=ai.service_model_name,
        service_model_provider=ai.service_model_provider,
        service_model_base_url=ai.service_model_base_url,
        service_model_api_key=ai.service_model_api_key,
        service_knowledge_base=ai.service_knowledge_base,
    )


def _build_product_context(
    db: Session, product_id: Optional[int], product_code: Optional[str]
) -> str:
    product = None
    if product_id:
        product = db.query(Product).filter(Product.id == product_id).first()
    if not product and product_code:
        product = (
            db.query(Product)
            .filter(Product.product_code == product_code.strip())
            .first()
        )
    if not product:
        return ""

    stages = (
        db.query(TraceStage)
        .filter(TraceStage.product_code == product.product_code)
        .order_by(TraceStage.stage_order.asc(), TraceStage.created_at.asc())
        .all()
    )

    stage_lines = []
    for stage in stages:
        try:
            stage_data = json.loads(stage.stage_data) if stage.stage_data else {}
        except Exception:
            stage_data = {}
        brief_data = (
            "；".join(
                f"{key}: {value}"
                for key, value in list(stage_data.items())[:6]
                if value not in (None, "", "null", "undefined")
            )
            or "暂无补充字段"
        )
        stage_lines.append(
            f"- 环节: {stage.stage_type.value}；操作人: {stage.operator_name or '未知'}；"
            f"单位: {stage.operator_company or '未填写'}；时间: {stage.created_at.isoformat()}；"
            f"数据: {brief_data}"
        )

    return (
        f"当前用户正在查看商品：\n"
        f"- 商品ID: {product.id}\n"
        f"- 商品编号: {product.product_code}\n"
        f"- 商品名称: {product.product_name}\n"
        f"- 类别: {product.category or '未填写'}\n"
        f"- 当前状态: {product.current_status.value}\n"
        f"- 流转环节:\n{chr(10).join(stage_lines) if stage_lines else '- 暂无环节记录'}\n"
        f"\n如果用户询问与该商品相关的问题，可以使用 product_lookup 和 trace_stages 工具获取更多详细信息。\n"
    )


def _get_qrcode_dir() -> Path:
    backend_dir = Path(__file__).resolve().parents[1]
    qrcode_dir = backend_dir / "qrcodes"
    qrcode_dir.mkdir(parents=True, exist_ok=True)
    return qrcode_dir


def _stage_qr_tasks(product_code: str, base_url: str | None) -> list[tuple[str, str]]:
    return [
        (
            f"{product_code}_farmer.png",
            build_stage_qr_url(product_code, "farmer", base_url=base_url),
        ),
        (
            f"{product_code}_logistics.png",
            build_stage_qr_url(product_code, "logistics", base_url=base_url),
        ),
        (
            f"{product_code}_factory.png",
            build_stage_qr_url(product_code, "factory", base_url=base_url),
        ),
        (
            f"{product_code}_store.png",
            build_stage_qr_url(product_code, "store", base_url=base_url),
        ),
        (
            f"{product_code}_consumer.png",
            build_consumer_trace_url(product_code, base_url=base_url),
        ),
    ]


# ========== 基础系统配置 ==========


@router.get("/public", response_model=PublicSystemSettingOut)
def get_public_system_setting(db: Session = Depends(get_db)):
    return _get_or_create_setting(db)


@router.get("", response_model=SystemSettingOut)
def get_system_setting(
    db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin)
):
    _ = current_admin
    return _get_or_create_setting(db)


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
    setting.qr_logo_url = (payload.qr_logo_url or "").strip() or None
    setting.company_name = (payload.company_name or "").strip() or None
    setting.contact_phone = (payload.contact_phone or "").strip() or None
    setting.contact_email = (payload.contact_email or "").strip() or None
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
    setting = _get_or_create_setting(db)
    logo_path = await save_upload_file(file, "logos/system")
    setting.system_logo_url = logo_path
    setting.updated_by = current_admin.id
    db.add(setting)
    db.commit()
    db.refresh(setting)
    return {"system_logo_url": setting.system_logo_url}


@router.post("/qr-logo")
async def upload_qr_logo(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    setting = _get_or_create_setting(db)
    logo_path = await save_upload_file(file, "logos/qrcode")
    setting.qr_logo_url = logo_path
    setting.updated_by = current_admin.id
    db.add(setting)
    db.commit()
    db.refresh(setting)
    return {"qr_logo_url": setting.qr_logo_url}


@router.post("/rebuild-qrcodes", response_model=QRCodeRebuildResponse)
def rebuild_all_qrcodes(
    request: Request,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    _ = current_admin
    qrcode_dir = _get_qrcode_dir()
    qr_logo_url = get_qr_logo_url(db)
    base_url = str(request.base_url) if request else None

    products = db.query(Product).order_by(Product.id.asc()).all()
    file_count = 0

    for product in products:
        for filename, qr_url in _stage_qr_tasks(product.product_code, base_url):
            save_qrcode_png(
                qr_url, qrcode_dir / filename, size=10, logo_path=qr_logo_url
            )
            file_count += 1

    return QRCodeRebuildResponse(
        success=True,
        message="历史二维码已按当前 Logo 配置重生成",
        product_count=len(products),
        file_count=file_count,
    )


# ========== AI 配置 ==========


@router.get("/ai-config", response_model=AISettingOut)
def get_ai_setting(
    db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin)
):
    _ = current_admin
    return _get_or_create_ai_setting(db)


@router.put("/ai-config", response_model=AISettingOut)
def update_ai_setting(
    payload: AISettingUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    setting = _get_or_create_ai_setting(db)
    fields = payload.model_fields_set
    if "service_model_name" in fields:
        setting.service_model_name = (payload.service_model_name or "").strip() or None
    if "service_model_provider" in fields:
        setting.service_model_provider = (
            payload.service_model_provider or ""
        ).strip() or None
    if "service_model_base_url" in fields:
        setting.service_model_base_url = (
            payload.service_model_base_url or ""
        ).strip() or None
    if "service_model_api_key" in fields:
        setting.service_model_api_key = (
            payload.service_model_api_key or ""
        ).strip() or None
    if "service_knowledge_base" in fields:
        setting.service_knowledge_base = (
            payload.service_knowledge_base or ""
        ).strip() or None
    setting.updated_by = current_admin.id

    db.add(setting)
    db.commit()
    db.refresh(setting)
    return setting


@router.post("/test-chat", response_model=AgentChatResponse)
def test_service_chat(
    payload: ServiceChatTestIn,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    _ = current_admin
    setting = _build_runtime_setting(db)
    product_context = _build_product_context(
        db, payload.product_id, payload.product_code
    )
    user_message = payload.message.strip()
    if product_context:
        user_message = f"{product_context}\n用户问题：{user_message}"

    result = run_agent(
        db=db, setting=setting, user_message=user_message, chat_history=payload.history
    )
    return AgentChatResponse(
        model=setting.service_model_name,
        reply=result.get("reply", ""),
        tool_calls=result.get("tool_calls", []),
        error=result.get("error"),
    )


@router.post("/public-chat", response_model=AgentChatResponse)
def public_service_chat(payload: ServiceChatTestIn, db: Session = Depends(get_db)):
    setting = _build_runtime_setting(db)
    product_context = _build_product_context(
        db, payload.product_id, payload.product_code
    )
    user_message = payload.message.strip()
    if product_context:
        user_message = f"{product_context}\n用户问题：{user_message}"

    result = run_agent(
        db=db, setting=setting, user_message=user_message, chat_history=payload.history
    )
    return AgentChatResponse(
        model=setting.service_model_name,
        reply=result.get("reply", ""),
        tool_calls=result.get("tool_calls", []),
        error=result.get("error"),
    )


# ========== 飞书配置 ==========


@router.get("/feishu-config", response_model=FeishuSettingOut)
def get_feishu_setting(
    db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin)
):
    _ = current_admin
    setting = _get_or_create_feishu_setting(db)
    return FeishuSettingOut(
        feishu_webhook_url=setting.webhook_url,
        feishu_webhook_secret=setting.webhook_secret,
        feishu_push_enabled=setting.push_enabled,
        updated_at=setting.updated_at,
    )


@router.put("/feishu-config", response_model=FeishuSettingOut)
def update_feishu_setting(
    payload: FeishuSettingUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    setting = _get_or_create_feishu_setting(db)
    setting.webhook_url = (payload.feishu_webhook_url or "").strip() or None
    setting.webhook_secret = (payload.feishu_webhook_secret or "").strip() or None
    setting.push_enabled = bool(payload.feishu_push_enabled)
    setting.updated_by = current_admin.id

    db.add(setting)
    db.commit()
    db.refresh(setting)
    return FeishuSettingOut(
        feishu_webhook_url=setting.webhook_url,
        feishu_webhook_secret=setting.webhook_secret,
        feishu_push_enabled=setting.push_enabled,
        updated_at=setting.updated_at,
    )


@router.post("/feishu/push-stats", response_model=FeishuPushResponse)
def push_stats_to_feishu(
    db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin)
):
    _ = current_admin
    setting = _get_or_create_feishu_setting(db)
    if not setting.webhook_url:
        return FeishuPushResponse(
            success=False, message="未配置飞书 Webhook 地址，请先在系统设置中配置"
        )

    try:
        service = FeishuWebhookService(
            webhook_url=setting.webhook_url, secret=setting.webhook_secret
        )
        result = service.send_stats_report(db)
        return FeishuPushResponse(success=True, message="推送成功", data=result)
    except FeishuWebhookError as e:
        return FeishuPushResponse(success=False, message=f"推送失败: {str(e)}")
    except Exception as e:
        return FeishuPushResponse(success=False, message=f"推送异常: {str(e)}")


@router.post("/feishu/test", response_model=FeishuPushResponse)
def test_feishu_webhook(
    db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin)
):
    setting = _get_or_create_feishu_setting(db)
    if not setting.webhook_url:
        return FeishuPushResponse(success=False, message="未配置飞书 Webhook 地址")

    try:
        service = FeishuWebhookService(
            webhook_url=setting.webhook_url, secret=setting.webhook_secret
        )
        result = service.send_text(
            f"【测试消息】农产品溯源平台 Webhook 配置测试成功！\n"
            f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"测试人: {current_admin.real_name or current_admin.username}"
        )
        return FeishuPushResponse(
            success=True,
            message="测试消息发送成功，请检查飞书群是否收到消息",
            data=result,
        )
    except FeishuWebhookError as e:
        return FeishuPushResponse(success=False, message=f"发送失败: {str(e)}")
    except Exception as e:
        return FeishuPushResponse(success=False, message=f"发送异常: {str(e)}")


# ========== 飞书渠道配置 ==========


class FeishuChannelOut(BaseModel):
    """飞书渠道配置输出"""

    feishu_app_id: Optional[str] = None
    feishu_app_secret: Optional[str] = None
    feishu_channel_enabled: bool = False
    updated_at: Optional[datetime] = None


class FeishuChannelUpdate(BaseModel):
    """飞书渠道配置更新"""

    feishu_app_id: Optional[str] = None
    feishu_app_secret: Optional[str] = None
    feishu_channel_enabled: Optional[bool] = False


@router.get("/feishu-channel", response_model=FeishuChannelOut)
def get_feishu_channel(
    db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin)
):
    """获取飞书渠道配置"""
    _ = current_admin
    setting = _get_or_create_setting(db)
    return FeishuChannelOut(
        feishu_app_id=setting.feishu_app_id,
        feishu_app_secret=setting.feishu_app_secret,
        feishu_channel_enabled=bool(setting.feishu_channel_enabled),
        updated_at=setting.updated_at,
    )


@router.put("/feishu-channel", response_model=FeishuChannelOut)
def update_feishu_channel(
    payload: FeishuChannelUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    """更新飞书渠道配置"""
    setting = _get_or_create_setting(db)

    if payload.feishu_app_id is not None:
        setting.feishu_app_id = payload.feishu_app_id.strip() or None
    if payload.feishu_app_secret is not None:
        setting.feishu_app_secret = payload.feishu_app_secret.strip() or None
    if payload.feishu_channel_enabled is not None:
        setting.feishu_channel_enabled = payload.feishu_channel_enabled

    setting.updated_by = current_admin.id

    db.add(setting)
    db.commit()
    db.refresh(setting)

    return FeishuChannelOut(
        feishu_app_id=setting.feishu_app_id,
        feishu_app_secret=setting.feishu_app_secret,
        feishu_channel_enabled=bool(setting.feishu_channel_enabled),
        updated_at=setting.updated_at,
    )


@router.post("/feishu-channel/test", response_model=FeishuPushResponse)
def test_feishu_channel(
    db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin)
):
    """测试飞书渠道连接"""
    setting = _get_or_create_setting(db)

    if not setting.feishu_app_id or not setting.feishu_app_secret:
        return FeishuPushResponse(success=False, message="未配置飞书应用 ID 或密钥")

    try:
        import requests

        # 获取 access_token
        url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal/"
        resp = requests.post(
            url,
            json={
                "app_id": setting.feishu_app_id,
                "app_secret": setting.feishu_app_secret,
            },
            timeout=10,
        )
        result = resp.json()

        if result.get("code", 0) == 0 and result.get("tenant_access_token"):
            return FeishuPushResponse(
                success=True, message="飞书渠道配置验证成功，连接正常"
            )
        else:
            return FeishuPushResponse(
                success=False, message=f"验证失败: {result.get('msg', '未知错误')}"
            )
    except Exception as e:
        return FeishuPushResponse(success=False, message=f"连接异常: {str(e)}")


class FeishuChatListResponse(BaseModel):
    """飞书群聊列表响应"""

    success: bool
    message: str
    chats: Optional[List[dict]] = None


@router.get("/feishu-channel/chats", response_model=FeishuChatListResponse)
def get_feishu_chats(
    db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin)
):
    """获取飞书机器人所在的群聊列表"""
    setting = _get_or_create_setting(db)

    if not setting.feishu_app_id or not setting.feishu_app_secret:
        return FeishuChatListResponse(
            success=False, message="未配置飞书应用 ID 或密钥", chats=None
        )

    try:
        import asyncio

        from backend.channel.feishu_channel import FeishuChannel

        # 创建渠道实例
        channel = FeishuChannel(
            {
                "app_id": setting.feishu_app_id,
                "app_secret": setting.feishu_app_secret,
            }
        )

        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            chats = loop.run_until_complete(channel.get_chat_list())
        finally:
            loop.close()

        return FeishuChatListResponse(
            success=True, message=f"获取到 {len(chats)} 个群聊", chats=chats
        )

    except ImportError as e:
        return FeishuChatListResponse(
            success=False, message=f"飞书 SDK 未安装: {str(e)}", chats=None
        )
    except Exception as e:
        return FeishuChatListResponse(
            success=False, message=f"获取群列表异常: {str(e)}", chats=None
        )


# ========== 飞书机器人服务 ==========


class FeishuBotStatusResponse(BaseModel):
    """飞书机器人服务状态响应"""

    running: bool
    active_chats: int
    message: Optional[str] = None


@router.get("/feishu-channel/bot/status", response_model=FeishuBotStatusResponse)
def get_feishu_bot_status(
    current_admin: User = Depends(get_current_admin),
):
    """获取飞书机器人服务状态"""
    from backend.services.feishu_bot_service import get_feishu_bot_service

    service = get_feishu_bot_service()
    status = service.get_status()
    return FeishuBotStatusResponse(
        running=status["running"],
        active_chats=status["active_chats"],
    )


@router.post("/feishu-channel/bot/start", response_model=FeishuPushResponse)
async def start_feishu_bot(
    current_admin: User = Depends(get_current_admin),
):
    """启动飞书机器人服务"""
    from backend.services.feishu_bot_service import get_feishu_bot_service

    service = get_feishu_bot_service()
    result = await service.start()
    return FeishuPushResponse(
        success=result["success"],
        message=result["message"],
    )


@router.post("/feishu-channel/bot/stop", response_model=FeishuPushResponse)
async def stop_feishu_bot(
    current_admin: User = Depends(get_current_admin),
):
    """停止飞书机器人服务"""
    from backend.services.feishu_bot_service import get_feishu_bot_service

    service = get_feishu_bot_service()
    result = await service.stop()
    return FeishuPushResponse(
        success=result["success"],
        message=result["message"],
    )


@router.post("/feishu-channel/bot/clear-history", response_model=FeishuPushResponse)
def clear_feishu_bot_history(
    chat_id: Optional[str] = None,
    current_admin: User = Depends(get_current_admin),
):
    """清除飞书机器人会话历史"""
    from backend.services.feishu_bot_service import get_feishu_bot_service

    service = get_feishu_bot_service()
    service.clear_chat_history(chat_id)
    msg = f"已清除会话 {chat_id} 的历史" if chat_id else "已清除所有会话历史"
    return FeishuPushResponse(success=True, message=msg)
