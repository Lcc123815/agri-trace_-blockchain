from datetime import datetime
from typing import Optional, List
import json

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from backend.models import Product, SystemSetting, TraceStage, User, get_db
from backend.routers.auth import get_current_admin
from backend.services.file_service import save_upload_file
from backend.services.agent_service import run_agent
from backend.services.feishu_webhook import FeishuWebhookService, FeishuWebhookError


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
    # 飞书配置
    feishu_webhook_url: Optional[str] = None
    feishu_webhook_secret: Optional[str] = None
    feishu_push_enabled: Optional[bool] = False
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
    # 飞书配置
    feishu_webhook_url: Optional[str] = None
    feishu_webhook_secret: Optional[str] = None
    feishu_push_enabled: Optional[bool] = False


class ServiceChatTestIn(BaseModel):
    """Agent 对话请求"""

    message: str
    history: Optional[List[dict]] = None
    product_id: Optional[int] = None  # 关联商品ID
    product_code: Optional[str] = None  # 关联商品编号


class AgentChatResponse(BaseModel):
    """Agent 对话响应"""

    model: Optional[str] = None
    reply: str
    tool_calls: Optional[List[dict]] = None  # 工具调用摘要
    error: Optional[str] = None  # 错误信息


# ========== 辅助函数 ==========


def _get_or_create_setting(db: Session) -> SystemSetting:
    """获取或创建系统设置"""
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


def _build_product_context(
    db: Session, product_id: Optional[int], product_code: Optional[str]
) -> str:
    """
    构建商品上下文（用于在对话开始时提供当前商品信息）

    """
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


@router.get("", response_model=SystemSettingOut)
def get_system_setting(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    """
    获取完整系统设置（需要管理员权限）

    包含 AI 模型配置和知识库等敏感信息。
    """
    _ = current_admin
    setting = _get_or_create_setting(db)
    return setting


@router.put("", response_model=SystemSettingOut)
def update_system_setting(
    payload: SystemSettingUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    """
    更新系统设置

    包括 AI 模型配置和知识库。
    """
    setting = _get_or_create_setting(db)
    setting.system_name = payload.system_name.strip() or "农产品溯源管理系统"
    setting.system_subtitle = (payload.system_subtitle or "").strip() or None
    setting.system_logo_url = (payload.system_logo_url or "").strip() or None
    setting.company_name = (payload.company_name or "").strip() or None
    setting.contact_phone = (payload.contact_phone or "").strip() or None
    setting.contact_email = (payload.contact_email or "").strip() or None
    setting.service_model_name = (payload.service_model_name or "").strip() or None
    setting.service_model_provider = (
        payload.service_model_provider or ""
    ).strip() or None
    setting.service_model_base_url = (
        payload.service_model_base_url or ""
    ).strip() or None
    setting.service_model_api_key = (
        payload.service_model_api_key or ""
    ).strip() or None
    setting.service_knowledge_base = (
        payload.service_knowledge_base or ""
    ).strip() or None
    # 飞书配置
    setting.feishu_webhook_url = (payload.feishu_webhook_url or "").strip() or None
    setting.feishu_webhook_secret = (
        payload.feishu_webhook_secret or ""
    ).strip() or None
    setting.feishu_push_enabled = payload.feishu_push_enabled or False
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
    上传系统 Logo

    Logo 在登录页和后台壳子复用，单独提供上传接口。
    """
    setting = _get_or_create_setting(db)
    logo_path = await save_upload_file(file, "logos/system")
    setting.system_logo_url = logo_path
    setting.updated_by = current_admin.id
    db.add(setting)
    db.commit()
    db.refresh(setting)
    return {"system_logo_url": setting.system_logo_url}


@router.post("/test-chat", response_model=AgentChatResponse)
def test_service_chat(
    payload: ServiceChatTestIn,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    """
    管理后台测试 Agent 对话

    使用 LangChain Agent，支持自主调用工具查询商品、溯源链、区块链等。

    功能：
    - 管理员测试 AI 配置是否正确
    - 支持历史对话上下文
    - 返回工具调用摘要便于调试

    请求参数：
    - message: 用户消息
    - history: 历史对话 [{"role": "user/assistant", "content": "..."}]
    - product_id/product_code: 可选，关联当前查看的商品

    返回：
    - reply: Agent 回复
    - tool_calls: 工具调用摘要（用于调试）
    - error: 错误信息（如有）
    """
    _ = current_admin
    setting = _get_or_create_setting(db)

    # 构建商品上下文提示（如果有）
    product_context = _build_product_context(
        db, payload.product_id, payload.product_code
    )

    # 如果有商品上下文，添加到用户消息开头
    user_message = payload.message.strip()
    if product_context:
        user_message = f"{product_context}\n用户问题：{user_message}"

    # 执行 Agent
    result = run_agent(
        db=db,
        setting=setting,
        user_message=user_message,
        chat_history=payload.history,
    )

    return AgentChatResponse(
        model=setting.service_model_name,
        reply=result.get("reply", ""),
        tool_calls=result.get("tool_calls", []),
        error=result.get("error"),
    )


@router.post("/public-chat", response_model=AgentChatResponse)
def public_service_chat(
    payload: ServiceChatTestIn,
    db: Session = Depends(get_db),
):
    """
    H5 公共 Agent 对话（无需鉴权）

    使用 LangChain Agent，支持自主调用工具查询商品、溯源链、区块链等。

    功能：
    - H5 溯源页客服入口
    - 支持历史对话上下文
    - 可关联当前查看的商品

    请求参数：
    - message: 用户消息
    - history: 历史对话 [{"role": "user/assistant", "content": "..."}]
    - product_id/product_code: 可选，关联当前查看的商品

    返回：
    - reply: Agent 回复
    - tool_calls: 工具调用摘要（前端可选择性展示）
    - error: 错误信息（如有）
    """
    setting = _get_or_create_setting(db)

    # 构建商品上下文提示（如果有）
    product_context = _build_product_context(
        db, payload.product_id, payload.product_code
    )

    # 如果有商品上下文，添加到用户消息开头
    user_message = payload.message.strip()
    if product_context:
        user_message = f"{product_context}\n用户问题：{user_message}"

    # 执行 Agent
    result = run_agent(
        db=db,
        setting=setting,
        user_message=user_message,
        chat_history=payload.history,
    )

    return AgentChatResponse(
        model=setting.service_model_name,
        reply=result.get("reply", ""),
        tool_calls=result.get("tool_calls", []),
        error=result.get("error"),
    )


# ========== 飞书推送接口 ==========


class FeishuPushResponse(BaseModel):
    """飞书推送响应"""
    success: bool
    message: str
    data: Optional[dict] = None


@router.post("/feishu/push-stats", response_model=FeishuPushResponse)
def push_stats_to_feishu(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    """
    手动推送统计报告到飞书

    需要先在系统设置中配置飞书 Webhook 地址。
    推送内容包括：商品统计、用户统计、溯源统计等。
    """
    _ = current_admin
    setting = _get_or_create_setting(db)

    # 检查飞书配置
    if not setting.feishu_webhook_url:
        return FeishuPushResponse(
            success=False,
            message="未配置飞书 Webhook 地址，请先在系统设置中配置",
        )

    try:
        # 创建飞书推送服务
        service = FeishuWebhookService(
            webhook_url=setting.feishu_webhook_url,
            secret=setting.feishu_webhook_secret,
        )

        # 发送统计报告
        result = service.send_stats_report(db)

        return FeishuPushResponse(
            success=True,
            message="推送成功",
            data=result,
        )

    except FeishuWebhookError as e:
        return FeishuPushResponse(
            success=False,
            message=f"推送失败: {str(e)}",
        )
    except Exception as e:
        return FeishuPushResponse(
            success=False,
            message=f"推送异常: {str(e)}",
        )


@router.post("/feishu/test", response_model=FeishuPushResponse)
def test_feishu_webhook(
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin),
):
    """
    测试飞书 Webhook 连通性

    发送一条测试消息到飞书群，验证配置是否正确。
    """
    _ = current_admin
    setting = _get_or_create_setting(db)

    # 检查飞书配置
    if not setting.feishu_webhook_url:
        return FeishuPushResponse(
            success=False,
            message="未配置飞书 Webhook 地址",
        )

    try:
        # 创建飞书推送服务
        service = FeishuWebhookService(
            webhook_url=setting.feishu_webhook_url,
            secret=setting.feishu_webhook_secret,
        )

        # 发送测试消息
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
        return FeishuPushResponse(
            success=False,
            message=f"发送失败: {str(e)}",
        )
    except Exception as e:
        return FeishuPushResponse(
            success=False,
            message=f"发送异常: {str(e)}",
        )
