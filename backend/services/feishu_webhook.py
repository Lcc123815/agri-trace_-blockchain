"""
飞书推送服务
"""

import base64
import hashlib
import hmac
import json
from datetime import datetime, date
from typing import Optional, Dict, Any, List
from urllib import request as urllib_request
from urllib.error import HTTPError, URLError
import socket

from sqlalchemy.orm import Session
from sqlalchemy import func

from backend.models import (
    Product,
    ProductStatus,
    User,
    UserRole,
    TraceStage,
    BlockchainBlock,
)


class FeishuWebhookError(Exception):
    """飞书 Webhook 错误"""

    pass


class FeishuWebhookService:
    """
    飞书 Webhook 推送服务

    使用方式:
        service = FeishuWebhookService(
            webhook_url="",
            secret="your-sign-secret"  # 可选
        )
        service.send_stats_report(db)
    """

    def __init__(
        self,
        webhook_url: str,
        secret: Optional[str] = None,
    ):
        """
        初始化飞书 Webhook 服务

        Args:
            webhook_url: Webhook 地址
            secret: 签名校验密钥（可选）
        """
        if not webhook_url:
            raise ValueError("Webhook URL 不能为空")

        self.webhook_url = webhook_url.strip()
        self.secret = secret.strip() if secret else None

    def _gen_sign(self, timestamp: int) -> str:
        """
        生成签名

        Args:
            timestamp: 当前时间戳

        Returns:
            签名字符串
        """
        if not self.secret:
            return ""

        # 拼接时间戳和签名校验码
        string_to_sign = f"{timestamp}\n{self.secret}"

        # 使用 HMAC-SHA256 加密
        hmac_code = hmac.new(
            string_to_sign.encode("utf-8"), digestmod=hashlib.sha256
        ).digest()

        # Base64 编码
        sign = base64.b64encode(hmac_code).decode("utf-8")

        return sign

    def _send_request(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        发送 HTTP 请求到飞书 Webhook

        Args:
            payload: 请求体

        Returns:
            响应结果
        """
        timestamp = int(datetime.now().timestamp())

        # 添加签名（如果配置了密钥）
        if self.secret:
            payload["timestamp"] = timestamp
            payload["sign"] = self._gen_sign(timestamp)

        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")

        req = urllib_request.Request(
            self.webhook_url,
            data=body,
            headers={
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with urllib_request.urlopen(req, timeout=10) as resp:
                result = json.loads(resp.read().decode("utf-8"))
        except HTTPError as error:
            raw = error.read().decode("utf-8", errors="ignore")
            try:
                parsed = json.loads(raw)
                error_msg = parsed.get("msg") or parsed.get("error") or raw
            except Exception:
                error_msg = raw or f"请求失败 ({error.code})"
            raise FeishuWebhookError(f"飞书推送失败: {error_msg}")
        except URLError as error:
            raise FeishuWebhookError(f"网络连接失败: {error.reason}")
        except socket.timeout:
            raise FeishuWebhookError("请求超时，请检查网络连接")
        except Exception as error:
            raise FeishuWebhookError(f"推送异常: {error}")

        # 检查返回结果
        if result.get("code") and result.get("code") != 0:
            raise FeishuWebhookError(f"飞书返回错误: {result.get('msg', '未知错误')}")

        return result

    def send_text(self, text: str) -> Dict[str, Any]:
        """
        发送普通文本消息

        Args:
            text: 文本内容

        Returns:
            响应结果
        """
        payload = {"msg_type": "text", "content": {"text": text}}
        return self._send_request(payload)

    def send_post(
        self, title: str, content: List[List[Dict[str, Any]]]
    ) -> Dict[str, Any]:
        """
        发送富文本消息

        Args:
            title: 消息标题
            content: 消息内容

        Returns:
            响应结果

        示例:
            content = [
                [{"tag": "text", "text": "商品总数: "}, {"tag": "text", "text": "100"}],
                [{"tag": "a", "text": "点击查看", "href": "https://example.com"}]
            ]
        """
        payload = {
            "msg_type": "post",
            "content": {"post": {"zh-CN": {"title": title, "content": content}}},
        }
        return self._send_request(payload)

    def send_stats_report(self, db: Session) -> Dict[str, Any]:
        """
        发送平台统计报告

        Args:
            db: SQLAlchemy Session

        Returns:
            响应结果
        """
        # 收集统计数据
        stats = self._collect_stats(db)

        # 构建富文本内容
        content = self._build_stats_content(stats)

        # 发送富文本消息
        today = date.today().strftime("%Y-%m-%d")
        title = f"农产品溯源平台日报 - {today}"

        return self.send_post(title, content)

    def _collect_stats(self, db: Session) -> Dict[str, Any]:
        """
        收集平台统计数据

        Args:
            db: SQLAlchemy Session

        Returns:
            统计数据字典
        """
        # 商品统计
        total_products = db.query(func.count(Product.id)).scalar() or 0

        status_distribution = {}
        for status in ProductStatus:
            count = (
                db.query(func.count(Product.id))
                .filter(Product.current_status == status)
                .scalar()
                or 0
            )
            status_distribution[status.value] = count

        # 计算完成率
        completed_count = status_distribution.get("completed", 0)
        completion_rate = (
            (completed_count / total_products * 100) if total_products > 0 else 0
        )

        # 用户统计
        total_users = db.query(func.count(User.id)).scalar() or 0

        role_distribution = {}
        for role in UserRole:
            count = (
                db.query(func.count(User.id)).filter(User.role == role).scalar() or 0
            )
            role_distribution[role.value] = count

        # 今日新增商品
        today = date.today()
        today_start = datetime.combine(today, datetime.min.time())
        today_new_products = (
            db.query(func.count(Product.id))
            .filter(Product.created_at >= today_start)
            .scalar()
            or 0
        )

        # 溯源环节统计
        total_stages = db.query(func.count(TraceStage.id)).scalar() or 0

        # 区块链统计
        total_blocks = db.query(func.count(BlockchainBlock.id)).scalar() or 0

        # 总扫码次数
        total_scans = db.query(func.sum(Product.scan_count)).scalar() or 0

        # 总查看次数
        total_views = db.query(func.sum(Product.trace_view_count)).scalar() or 0

        return {
            "total_products": total_products,
            "status_distribution": status_distribution,
            "completion_rate": round(completion_rate, 2),
            "total_users": total_users,
            "role_distribution": role_distribution,
            "today_new_products": today_new_products,
            "total_stages": total_stages,
            "total_blocks": total_blocks,
            "total_scans": total_scans,
            "total_views": total_views,
        }

    def _build_stats_content(self, stats: Dict[str, Any]) -> List[List[Dict[str, Any]]]:
        """
        构建富文本消息内容

        Args:
            stats: 统计数据

        Returns:
            富文本内容
        """
        content = []

        # === 商品统计 ===
        content.append([{"tag": "text", "text": "📦 商品统计"}])
        content.append(
            [{"tag": "text", "text": f"商品总数: {stats['total_products']} 个"}]
        )
        content.append(
            [{"tag": "text", "text": f"今日新增: {stats['today_new_products']} 个"}]
        )
        content.append(
            [{"tag": "text", "text": f"溯源完成率: {stats['completion_rate']}%"}]
        )

        # 空行
        content.append([{"tag": "text", "text": ""}])

        # === 状态分布 ===
        content.append([{"tag": "text", "text": "📊 商品状态分布"}])

        status_labels = {
            "created": "待农户填写",
            "farmer_filled": "待运输扫码",
            "farmer_done": "运输中",
            "logistics_filled": "待工厂扫码",
            "logistics_done": "加工中",
            "factory_filled": "待商店扫码",
            "factory_done": "入库中",
            "store_done": "商店已入库",
            "completed": "溯源完成",
        }

        for status, count in stats["status_distribution"].items():
            if count > 0:
                label = status_labels.get(status, status)
                content.append([{"tag": "text", "text": f"  • {label}: {count} 个"}])

        # 空行
        content.append([{"tag": "text", "text": ""}])

        # === 用户统计 ===
        content.append([{"tag": "text", "text": "👥 用户统计"}])
        content.append(
            [{"tag": "text", "text": f"用户总数: {stats['total_users']} 人"}]
        )

        role_labels = {
            "super_admin": "超级管理员",
            "admin": "管理员",
            "farmer": "农户",
            "logistics": "运输方",
            "factory": "工厂",
            "store": "商店",
            "auditor": "审计员",
        }

        role_summary = []
        for role, count in stats["role_distribution"].items():
            if count > 0:
                label = role_labels.get(role, role)
                role_summary.append(f"{label}: {count}")

        if role_summary:
            content.append(
                [{"tag": "text", "text": f"角色分布: {' | '.join(role_summary)}"}]
            )

        # 空行
        content.append([{"tag": "text", "text": ""}])

        # === 溯源统计 ===
        content.append([{"tag": "text", "text": "🔗 溯源统计"}])
        content.append(
            [{"tag": "text", "text": f"溯源环节: {stats['total_stages']} 条"}]
        )
        content.append(
            [{"tag": "text", "text": f"区块链记录: {stats['total_blocks']} 个"}]
        )
        content.append(
            [{"tag": "text", "text": f"总扫码次数: {stats['total_scans']} 次"}]
        )
        content.append(
            [{"tag": "text", "text": f"总查看次数: {stats['total_views']} 次"}]
        )

        # 空行
        content.append([{"tag": "text", "text": ""}])

        # === 时间戳 ===
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        content.append([{"tag": "text", "text": f"⏰ 推送时间: {now}"}])

        return content

    def send_alert(
        self, title: str, message: str, level: str = "warning"
    ) -> Dict[str, Any]:
        """
        发送告警消息

        Args:
            title: 告警标题
            message: 告警内容
            level: 告警级别 (info/warning/error)

        Returns:
            响应结果
        """
        level_icons = {
            "info": "ℹ️",
            "warning": "⚠️",
            "error": "❌",
        }
        icon = level_icons.get(level, "📢")

        content = [
            [{"tag": "text", "text": f"{icon} {title}"}],
            [{"tag": "text", "text": ""}],
            [{"tag": "text", "text": message}],
        ]

        return self.send_post(f"系统告警 - {title}", content)


def send_stats_to_feishu(
    db: Session, webhook_url: str, secret: Optional[str] = None
) -> Dict[str, Any]:
    """
    发送统计报告到飞书

    Args:
        db: SQLAlchemy Session
        webhook_url: Webhook 地址
        secret: 签名密钥（可选）

    Returns:
        响应结果
    """
    service = FeishuWebhookService(webhook_url, secret)
    return service.send_stats_report(db)
