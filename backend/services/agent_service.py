"""
Agent 服务
"""

import json
from typing import List, Optional, Dict, Any

from langchain_openai import ChatOpenAI
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import HumanMessage, AIMessage
from sqlalchemy.orm import Session

from backend.models import SystemSetting
from backend.services.tools import get_tools


def build_system_prompt(setting: SystemSetting) -> str:
    """
    构建 Agent 系统提示词

    Args:
        setting: SystemSetting 配置对象

    Returns:
        系统提示词字符串
    """
    knowledge_base = (setting.service_knowledge_base or "").strip()

    return (
        "你是农产品溯源平台的智能客服助手。\n"
        "\n"
        "角色设定:\n"
        "- 你的语气要客气、温柔、耐心，像认真接待用户的人工客服\n"
        "- 回答尽量简洁、好懂，并给出明确下一步建议\n"
        "- 不要编造系统里没有的数据，如果查不到就明确说明\n"
        "- 如果用户的问题超出了你的能力范围，引导用户联系管理员或人工客服\n"
        "\n"
        "你可以使用以下工具来帮助用户:\n"
        "- product_lookup: 查询商品详细信息（编号、名称、状态、扫码次数等）\n"
        "- product_search: 搜索商品列表（可按状态、类别、关键词筛选）\n"
        "- trace_stages: 获取商品的溯源环节详情（农户、运输、工厂、商店）\n"
        "- blockchain_verify: 验证商品区块链完整性（检查哈希链条是否被篡改）\n"
        "- stats_summary: 获取系统统计（商品总数、状态分布、用户数量等）\n"
        "- user_query: 查询用户信息（可按ID、用户名、角色查询）\n"
        "- log_search: 搜索操作日志（可按操作类型、用户名筛选）\n"
        "\n"
        "使用工具的注意事项:\n"
        "- 每次调用工具时确保参数正确\n"
        "- 工具返回的是JSON格式数据，你需要解析并转化为友好的自然语言回答\n"
        "- 如果需要多个工具才能回答问题，可以依次调用\n"
        "- 不要重复调用同一个工具获取相同的数据\n"
        "\n"
        f"知识库配置:\n{knowledge_base if knowledge_base else '未配置知识库内容，请依据系统实际数据回答'}\n"
    )


def create_agent_executor(
    db: Session,
    setting: SystemSetting,
) -> AgentExecutor:
    """
    创建 LangChain Agent Executor

    Args:
        db: SQLAlchemy Session
        setting: SystemSetting 配置对象

    Returns:
        AgentExecutor 实例
    """
    llm = ChatOpenAI(
        model=setting.service_model_name or "gpt-3.5-turbo",
        base_url=setting.service_model_base_url,
        api_key=setting.service_model_api_key,
        temperature=0.2,
    )

    tools = get_tools(db)

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", build_system_prompt(setting)),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]
    )

    agent = create_tool_calling_agent(llm, tools, prompt)

    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True, 
        max_iterations=5,
        handle_parsing_errors=True,
        max_execution_time=60,
    )

    return agent_executor


def convert_history_to_messages(history: Optional[List[dict]]) -> List[Any]:
    """
    将历史对话转换为 LangChain 消息格式

    Args:
        history: 历史对话列表 [{"role": "user/assistant", "content": "..."}]

    Returns:
        LangChain 消息列表
    """
    messages = []
    for msg in (history or [])[-8:]:
        role = msg.get("role", "")
        content = msg.get("content", "")

        if role == "user":
            messages.append(HumanMessage(content=content))
        elif role == "assistant":
            messages.append(AIMessage(content=content))

    return messages


def extract_tool_calls_summary(intermediate_steps: List[tuple]) -> List[dict]:
    """
    提取工具调用摘要

    Args:
        intermediate_steps: AgentExecutor 的中间步骤

    Returns:
        工具调用摘要列表
    """
    calls = []
    for action, observation in intermediate_steps:
        calls.append(
            {
                "tool": action.tool,
                "tool_input": action.tool_input,
                "output_preview": str(observation)[:300] if observation else "",
            }
        )
    return calls


def run_agent(
    db: Session,
    setting: SystemSetting,
    user_message: str,
    chat_history: Optional[List[dict]] = None,
) -> Dict[str, Any]:
    """
    执行 Agent 对话

    Args:
        db: SQLAlchemy Session
        setting: SystemSetting 配置对象
        user_message: 用户消息
        chat_history: 历史对话

    Returns:
        {
            "reply": str,  # Agent 回复
            "tool_calls": list[dict],  # 工具调用摘要
            "intermediate_steps": list,  # 完整中间步骤
            "error": Optional[str],  # 错误信息（如有）
        }
    """
    try:
        if not user_message or not user_message.strip():
            return {
                "reply": "请输入您的问题，我会尽力帮助您。",
                "tool_calls": [],
                "intermediate_steps": [],
            }

        if not setting.service_model_base_url:
            return {
                "reply": "系统尚未配置AI模型地址，请联系管理员配置。",
                "tool_calls": [],
                "intermediate_steps": [],
                "error": "未配置模型地址",
            }

        if not setting.service_model_api_key:
            return {
                "reply": "系统尚未配置AI模型密钥，请联系管理员配置。",
                "tool_calls": [],
                "intermediate_steps": [],
                "error": "未配置模型密钥",
            }

        agent_executor = create_agent_executor(db, setting)

        history_messages = convert_history_to_messages(chat_history)

        result = agent_executor.invoke(
            {
                "input": user_message.strip(),
                "chat_history": history_messages,
            }
        )

        reply = result.get("output", "")
        intermediate_steps = result.get("intermediate_steps", [])
        tool_calls = extract_tool_calls_summary(intermediate_steps)

        return {
            "reply": reply,
            "tool_calls": tool_calls,
            "intermediate_steps": intermediate_steps,
        }

    except Exception as e:
        error_msg = str(e)

        if "timeout" in error_msg.lower():
            friendly_msg = "AI模型响应超时，请稍后重试，或联系管理员更换更快的模型。"
        elif "connection" in error_msg.lower() or "network" in error_msg.lower():
            friendly_msg = (
                "AI模型服务连接失败，请检查网络或联系管理员确认模型地址配置。"
            )
        elif "api_key" in error_msg.lower() or "authentication" in error_msg.lower():
            friendly_msg = "AI模型认证失败，请联系管理员检查模型密钥配置。"
        elif "rate limit" in error_msg.lower():
            friendly_msg = "AI模型调用频率超限，请稍后重试。"
        else:
            friendly_msg = f"AI服务调用失败：{error_msg}"

        return {
            "reply": friendly_msg,
            "tool_calls": [],
            "intermediate_steps": [],
            "error": error_msg,
        }
