"""
飞书消息渠道
- feishu_app_id: 飞书应用 ID
- feishu_app_secret: 飞书应用密钥
"""

import json
import asyncio
import logging
from typing import Any, Dict, List, Optional

from backend.channel.base import MessageChannel, Message, MessageType, MessageCallback

# 飞书文本消息最大长度
FEISHU_TEXT_CHUNK = 4000

logger = logging.getLogger(__name__)

try:
    import lark_oapi as lark
    from lark_oapi.api.im.v1 import (
        CreateMessageRequest,
        CreateMessageRequestBody,
    )

    LARK_AVAILABLE = True
except ImportError:
    LARK_AVAILABLE = False


def _split_long_text(text: str, max_len: int = FEISHU_TEXT_CHUNK) -> List[str]:
    """将长文本切分为多条消息"""
    if not text or len(text) <= max_len:
        return [text] if text else []

    chunks = []
    paragraphs = text.split("\n\n")
    current = ""

    for para in paragraphs:
        if len(current) + len(para) + 2 <= max_len:
            current = current + "\n\n" + para if current else para
        else:
            if current:
                chunks.append(current)
            if len(para) > max_len:
                for i in range(0, len(para), max_len):
                    chunks.append(para[i : i + max_len])
            else:
                current = para

    if current:
        chunks.append(current)

    return chunks


class FeishuChannel(MessageChannel):
    """
    飞书消息渠道

    基于飞书开放平台 SDK 实现消息收发。
    """

    def __init__(self, config: Dict[str, Any]):
        """初始化飞书渠道"""
        super().__init__(config)

        if not LARK_AVAILABLE:
            raise ImportError("飞书 SDK 未安装，请执行: pip install lark-oapi")

        self.app_id = config.get("app_id", "")
        self.app_secret = config.get("app_secret", "")

        if not self.app_id or not self.app_secret:
            raise ValueError("飞书配置不完整，需要 app_id 和 app_secret")

        self.client = (
            lark.Client.builder()
            .app_id(self.app_id)
            .app_secret(self.app_secret)
            .build()
        )

        self._ws_client = None
        self._running = False

        # 消息去重缓存
        self._processed_messages: Dict[str, float] = {}

        logger.info(f"飞书渠道初始化完成")

    async def start(self, callback: MessageCallback) -> None:
        """启动飞书 WebSocket 连接"""
        import threading

        self._set_callback(callback)
        self._running = True

        event_handler = (
            lark.EventDispatcherHandler.builder("", "")
            .register_p2_im_message_receive_v1(self._handle_message_event)
            .build()
        )

        self._ws_client = lark.ws.Client(
            self.app_id,
            self.app_secret,
            event_handler=event_handler,
            log_level=lark.LogLevel.INFO,
        )

        logger.info("飞书 WebSocket 连接启动中...")

        def run_ws():
            try:
                self._ws_client.start()
            except Exception as e:
                logger.error(f"飞书 WebSocket 异常: {e}")

        self._ws_thread = threading.Thread(target=run_ws, daemon=True)
        self._ws_thread.start()

        logger.info("飞书渠道已启动")

        while self._running:
            await asyncio.sleep(1)

    async def stop(self) -> None:
        """停止飞书连接"""
        self._running = False
        logger.info("飞书渠道已停止")

    def _handle_message_event(self, data) -> None:
        """处理飞书消息事件"""
        try:
            if not data.event or not data.event.message:
                return

            msg = data.event.message

            # 消息去重
            message_id = msg.message_id
            if not message_id or self._is_duplicate_message(message_id):
                return

            self._mark_message_processed(message_id)

            logger.info(f"收到飞书消息，类型: {msg.message_type}")

            if msg.message_type == "text":
                self._handle_text_message(msg, data)
            elif msg.message_type == "image":
                self._handle_image_message(msg, data)

        except Exception as e:
            logger.error(f"处理飞书消息失败: {e}")

    def _handle_text_message(self, msg, data) -> None:
        """处理文本消息"""
        try:
            content_json = json.loads(msg.content)
            raw_text = content_json.get("text", "").strip()

            if "@_user" in raw_text:
                clean_text = raw_text.split(" ", 1)[-1] if " " in raw_text else raw_text
            else:
                clean_text = raw_text

            message = Message(
                chat_id=msg.chat_id,
                user_id=data.event.sender.sender_id.user_id
                if data.event.sender
                else "",
                content=clean_text,
                msg_type=MessageType.TEXT,
                msg_id=msg.message_id,
                is_group=msg.chat_type == "group",
                raw_data={"event": data},
            )

            if self._callback:
                loop = asyncio.get_event_loop()
                loop.create_task(self._dispatch_message(message))

        except Exception as e:
            logger.error(f"处理文本消息失败: {e}")

    def _handle_image_message(self, msg, data) -> None:
        """处理图片消息"""
        try:
            content_json = json.loads(msg.content)
            image_key = content_json.get("image_key", "")

            if not image_key:
                return

            message = Message(
                chat_id=msg.chat_id,
                user_id=data.event.sender.sender_id.user_id
                if data.event.sender
                else "",
                content="用户发送了一张图片",
                msg_type=MessageType.IMAGE,
                msg_id=msg.message_id,
                is_group=msg.chat_type == "group",
                image_url=f"feishu://image/{image_key}",
                raw_data={"event": data, "image_key": image_key},
            )

            if self._callback:
                loop = asyncio.get_event_loop()
                loop.create_task(self._dispatch_message(message))

        except Exception as e:
            logger.error(f"处理图片消息失败: {e}")

    async def send_text(self, chat_id: str, text: str) -> bool:
        """发送文本消息"""
        chunks = _split_long_text(text, FEISHU_TEXT_CHUNK)
        all_ok = True

        for i, chunk in enumerate(chunks):
            try:
                if i > 0:
                    await asyncio.sleep(0.3)

                request = (
                    CreateMessageRequest.builder()
                    .receive_id_type("chat_id")
                    .request_body(
                        CreateMessageRequestBody.builder()
                        .receive_id(chat_id)
                        .msg_type("text")
                        .content(json.dumps({"text": chunk}))
                        .build()
                    )
                    .build()
                )

                response = await asyncio.to_thread(
                    self.client.im.v1.message.create, request
                )

                if not response.success():
                    logger.error(f"飞书消息发送失败: {response.msg}")
                    all_ok = False

            except Exception as e:
                logger.error(f"发送飞书消息异常: {e}")
                all_ok = False

        return all_ok

    async def send_card(
        self, chat_id: str, title: str, content: str, buttons: Optional[list] = None
    ) -> bool:
        """发送交互式卡片"""
        try:
            card = {
                "config": {"wide_screen_mode": True},
                "header": {
                    "title": {"tag": "plain_text", "content": title},
                    "template": "turquoise",
                },
                "elements": [
                    {"tag": "div", "text": {"tag": "lark_md", "content": content}},
                    {"tag": "hr"},
                    {
                        "tag": "note",
                        "elements": [
                            {"tag": "plain_text", "content": "农产品溯源平台"}
                        ],
                    },
                ],
            }

            if buttons:
                button_elements = []
                for btn in buttons:
                    button_elements.append(
                        {
                            "tag": "button",
                            "text": {
                                "tag": "plain_text",
                                "content": btn.get("text", ""),
                            },
                            "type": btn.get("type", "primary"),
                            "url": btn.get("url", ""),
                        }
                    )
                card["elements"].insert(
                    -2, {"tag": "action", "actions": button_elements}
                )

            request = (
                CreateMessageRequest.builder()
                .receive_id_type("chat_id")
                .request_body(
                    CreateMessageRequestBody.builder()
                    .receive_id(chat_id)
                    .msg_type("interactive")
                    .content(json.dumps(card))
                    .build()
                )
                .build()
            )

            response = await asyncio.to_thread(
                self.client.im.v1.message.create, request
            )

            return response.success()

        except Exception as e:
            logger.error(f"发送飞书卡片异常: {e}")
            return False

    async def send_image(self, chat_id: str, image_url: str) -> bool:
        """发送图片"""
        try:
            import requests
            import io
            from lark_oapi.api.im.v1 import CreateImageRequest, CreateImageRequestBody

            response = requests.get(image_url, timeout=30)
            response.raise_for_status()

            upload_request = (
                CreateImageRequest.builder()
                .request_body(
                    CreateImageRequestBody.builder()
                    .image_type("message")
                    .image(io.BytesIO(response.content))
                    .build()
                )
                .build()
            )

            upload_response = await asyncio.to_thread(
                self.client.im.v1.image.create, upload_request
            )

            if not upload_response.success():
                return await self._send_image_link_card(chat_id, image_url)

            image_key = upload_response.data.image_key

            msg_request = (
                CreateMessageRequest.builder()
                .receive_id_type("chat_id")
                .request_body(
                    CreateMessageRequestBody.builder()
                    .receive_id(chat_id)
                    .msg_type("image")
                    .content(json.dumps({"image_key": image_key}))
                    .build()
                )
                .build()
            )

            msg_response = await asyncio.to_thread(
                self.client.im.v1.message.create, msg_request
            )

            return msg_response.success()

        except Exception as e:
            logger.error(f"发送飞书图片异常: {e}")
            return await self._send_image_link_card(chat_id, image_url)

    async def _send_image_link_card(self, chat_id: str, image_url: str) -> bool:
        """发送图片链接卡片"""
        return await self.send_card(
            chat_id,
            "图片",
            f"![图片]({image_url})",
            [{"text": "查看原图", "url": image_url}],
        )

    async def get_chat_list(self) -> List[Dict[str, Any]]:
        """
        获取机器人所在的群聊列表

        Returns:
            List[Dict]: 群聊列表，每个包含 chat_id, name, owner_id 等
        """
        try:
            import requests

            # 获取 tenant_access_token
            auth_url = (
                "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal/"
            )
            auth_resp = requests.post(
                auth_url,
                json={"app_id": self.app_id, "app_secret": self.app_secret},
                timeout=10,
            )
            auth_data = auth_resp.json()

            if auth_data.get("code", 0) != 0:
                logger.error(f"获取 tenant_access_token 失败: {auth_data.get('msg')}")
                return []

            tenant_access_token = auth_data.get("tenant_access_token")

            # 获取群列表
            chats_url = "https://open.feishu.cn/open-apis/im/v1/chats"
            headers = {
                "Authorization": f"Bearer {tenant_access_token}",
                "Content-Type": "application/json",
            }
            params = {"page_size": 100}

            chats_resp = requests.get(
                chats_url, headers=headers, params=params, timeout=10
            )
            chats_data = chats_resp.json()

            if chats_data.get("code", 0) != 0:
                logger.error(f"获取群列表失败: {chats_data.get('msg')}")
                return []

            chats = []
            items = chats_data.get("data", {}).get("items", [])
            for chat in items:
                chats.append(
                    {
                        "chat_id": chat.get("chat_id", ""),
                        "name": chat.get("name", "未命名群聊"),
                        "owner_id": chat.get("owner_id", ""),
                        "avatar": chat.get("avatar", ""),
                        "chat_type": "group",
                    }
                )

            logger.info(f"获取到 {len(chats)} 个群聊")
            return chats

        except Exception as e:
            logger.error(f"获取群列表异常: {e}")
            return []

    def _is_duplicate_message(self, message_id: str) -> bool:
        """检查是否为重复消息"""
        import time

        return message_id in self._processed_messages

    def _mark_message_processed(self, message_id: str) -> None:
        """标记消息已处理"""
        import time

        self._processed_messages[message_id] = time.time()

        # 清理过期缓存
        now = time.time()
        expired = [
            mid for mid, ts in self._processed_messages.items() if now - ts > 3600
        ]
        for mid in expired:
            del self._processed_messages[mid]
