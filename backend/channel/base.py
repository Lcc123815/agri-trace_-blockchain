"""
消息渠道基类

"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Dict, Optional


class MessageType(Enum):
    """消息类型"""

    TEXT = "text"
    IMAGE = "image"
    CARD = "card"


@dataclass
class Message:

    chat_id: str  # 会话 ID
    content: str  # 消息内容
    msg_type: MessageType = MessageType.TEXT  # 消息类型
    msg_id: str = ""  # 消息 ID
    user_id: str = ""  # 发送者 ID
    is_group: bool = False  # 是否群聊
    image_url: Optional[str] = None  # 图片 URL（图片消息时）
    raw_data: Dict[str, Any] = field(default_factory=dict)  # 原始数据


# 消息回调类型
MessageCallback = Callable[[Message], None]


class MessageChannel(ABC):

    def __init__(self, config: Dict[str, Any]):
        """
        初始化渠道

        Args:
            config: 渠道配置
        """
        self.config = config
        self._callback: Optional[MessageCallback] = None

    def _set_callback(self, callback: MessageCallback) -> None:
        """设置消息回调"""
        self._callback = callback

    async def _dispatch_message(self, message: Message) -> None:
        """分发消息到回调"""
        if self._callback:
            await self._callback(message)

    @abstractmethod
    async def start(self, callback: MessageCallback) -> None:
        """
        启动渠道

        Args:
            callback: 消息回调函数
        """
        pass

    @abstractmethod
    async def stop(self) -> None:
        """停止渠道"""
        pass

    @abstractmethod
    async def send_text(self, chat_id: str, text: str) -> bool:
        """
        发送文本消息

        Args:
            chat_id: 会话 ID
            text: 文本内容

        Returns:
            bool: 是否发送成功
        """
        pass

    async def send_card(
        self, chat_id: str, title: str, content: str, buttons: Optional[list] = None
    ) -> bool:
        """
        发送卡片消息

        Args:
            chat_id: 会话 ID
            title: 卡片标题
            content: 卡片内容
            buttons: 按钮列表

        Returns:
            bool: 是否发送成功
        """
        # 默认实现：发送文本
        text = f"【{title}】\n{content}"
        return await self.send_text(chat_id, text)

    async def send_image(self, chat_id: str, image_url: str) -> bool:
        """
        发送图片

        Args:
            chat_id: 会话 ID
            image_url: 图片 URL

        Returns:
            bool: 是否发送成功
        """
        # 默认实现：发送图片链接
        text = f"[图片] {image_url}"
        return await self.send_text(chat_id, text)
