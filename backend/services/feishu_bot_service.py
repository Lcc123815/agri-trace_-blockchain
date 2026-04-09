"""
飞书机器人服务
"""

import asyncio
import logging
from typing import Optional, Dict, Any

from sqlalchemy.orm import Session

from backend.channel.feishu_channel import FeishuChannel
from backend.channel.base import Message
from backend.services.agent_service import run_agent
from backend.models import SessionLocal, SystemSetting

logger = logging.getLogger(__name__)


class FeishuBotService:
    """
    飞书机器人服务

    管理飞书渠道的生命周期，处理消息并调用 Agent 回复。
    """

    _instance: Optional["FeishuBotService"] = None
    _channel: Optional[FeishuChannel] = None
    _running: bool = False
    _task: Optional[asyncio.Task] = None

    _chat_histories: Dict[str, list] = {}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    @classmethod
    def get_instance(cls) -> "FeishuBotService":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    def is_running(self) -> bool:
        """检查服务是否运行中"""
        return self._running

    async def start(self) -> Dict[str, Any]:
        """
        启动飞书机器人服务

        Returns:
            {"success": bool, "message": str}
        """
        if self._running:
            return {"success": False, "message": "飞书机器人服务已在运行中"}

        # 获取配置
        db = SessionLocal()
        try:
            setting = db.query(SystemSetting).first()
            if not setting:
                return {"success": False, "message": "系统配置不存在"}

            app_id = setting.feishu_app_id
            app_secret = setting.feishu_app_secret

            if not app_id or not app_secret:
                return {"success": False, "message": "飞书渠道未配置 App ID 或 Secret"}

            # 创建渠道
            self._channel = FeishuChannel(
                {
                    "app_id": app_id,
                    "app_secret": app_secret,
                }
            )

            self._running = True

            # 启动渠道监听
            if self._channel:
                self._task = asyncio.create_task(
                    self._channel.start(self._handle_message)
                )

            logger.info("飞书机器人服务已启动")
            return {"success": True, "message": "飞书机器人服务启动成功"}

        except ImportError as e:
            self._running = False
            return {"success": False, "message": f"飞书 SDK 未安装: {str(e)}"}
        except Exception as e:
            self._running = False
            logger.error(f"启动飞书机器人服务失败: {e}")
            return {"success": False, "message": f"启动失败: {str(e)}"}
        finally:
            db.close()

    async def stop(self) -> Dict[str, Any]:
        """
        停止飞书机器人服务

        Returns:
            {"success": bool, "message": str}
        """
        if not self._running:
            return {"success": False, "message": "飞书机器人服务未运行"}

        try:
            self._running = False

            if self._channel:
                await self._channel.stop()
                self._channel = None

            if self._task:
                self._task.cancel()
                self._task = None

            # 清理会话历史
            self._chat_histories.clear()

            logger.info("飞书机器人服务已停止")
            return {"success": True, "message": "飞书机器人服务已停止"}

        except Exception as e:
            logger.error(f"停止飞书机器人服务失败: {e}")
            return {"success": False, "message": f"停止失败: {str(e)}"}

    async def _handle_message(self, message: Message) -> None:
        """
        处理收到的消息

        Args:
            message: 消息对象
        """
        if not self._running or not self._channel:
            return

        try:
            # 忽略非文本消息
            if message.msg_type.value != "text":
                return

            user_message = message.content.strip()
            if not user_message:
                return

            chat_id = message.chat_id

            logger.info(f"处理飞书消息 [chat_id={chat_id}]: {user_message[:50]}...")

            # 获取会话历史
            history = self._chat_histories.get(chat_id, [])

            # 调用 Agent
            db = SessionLocal()
            try:
                setting = db.query(SystemSetting).first()
                if not setting:
                    await self._channel.send_text(chat_id, "系统配置错误，请联系管理员")
                    return

                result = run_agent(
                    db=db,
                    setting=setting,
                    user_message=user_message,
                    chat_history=history,
                )

                reply = result.get("reply", "抱歉，我暂时无法回答这个问题。")

                # 更新会话历史
                history.append({"role": "user", "content": user_message})
                history.append({"role": "assistant", "content": reply})
                # 保留最近 10 轮对话
                self._chat_histories[chat_id] = history[-20:]

                # 发送回复
                await self._channel.send_text(chat_id, reply)

                logger.info(f"飞书消息已回复 [chat_id={chat_id}]")

            finally:
                db.close()

        except Exception as e:
            logger.error(f"处理飞书消息失败: {e}")
            if self._channel and message.chat_id:
                try:
                    await self._channel.send_text(
                        message.chat_id, "抱歉，处理消息时出现错误，请稍后重试。"
                    )
                except Exception:
                    pass

    def clear_chat_history(self, chat_id: Optional[str] = None) -> None:
        """
        清除会话历史

        Args:
            chat_id: 指定会话 ID，为 None 时清除所有
        """
        if chat_id:
            self._chat_histories.pop(chat_id, None)
        else:
            self._chat_histories.clear()

    def get_status(self) -> Dict[str, Any]:
        """
        获取服务状态

        Returns:
            状态信息
        """
        return {
            "running": self._running,
            "active_chats": len(self._chat_histories),
        }


def get_feishu_bot_service() -> FeishuBotService:
    """获取飞书机器人服务实例"""
    return FeishuBotService.get_instance()
