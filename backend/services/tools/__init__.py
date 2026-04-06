"""
LangChain Agent 工具集注册
"""

from langchain_core.tools import StructuredTool

from backend.services.tools.product_tools import (
    product_lookup_impl,
    product_search_impl,
)
from backend.services.tools.trace_tools import trace_stages_impl
from backend.services.tools.blockchain_tools import blockchain_verify_impl
from backend.services.tools.stats_tools import stats_summary_impl
from backend.services.tools.user_tools import user_query_impl
from backend.services.tools.log_tools import log_search_impl


def get_tools(db_session):
    """
    获取所有 Agent 工具（注入 db session）

    Args:
        db_session: SQLAlchemy Session

    Returns:
        List[StructuredTool]: LangChain 工具列表
    """
    tools = [
        # 商品工具
        StructuredTool.from_function(
            name="product_lookup",
            description=(
                "查询商品的详细信息，包括编号、名称、类别、当前状态、扫码次数等。"
                "当你需要了解某个具体商品时使用此工具。"
            ),
            func=lambda product_code: product_lookup_impl(db_session, product_code),
        ),
        StructuredTool.from_function(
            name="product_search",
            description=(
                "搜索商品列表，可按状态、类别、关键词筛选。"
                "返回最多20个商品的简要信息。"
                "参数说明："
                "- status: 商品状态，可选值: created, farmer_filled, farmer_done, "
                "logistics_filled, logistics_done, factory_filled, factory_done, store_done, completed"
                "- category: 商品类别"
                "- keyword: 商品名称关键词"
            ),
            func=lambda status=None, category=None, keyword=None: product_search_impl(
                db_session, status, category, keyword
            ),
        ),
        # 溯源工具
        StructuredTool.from_function(
            name="trace_stages",
            description=(
                "获取商品的所有溯源环节详情，包括农户种植、运输、工厂加工、商店入库等环节。"
                "返回每个环节的操作人、时间、数据、区块链哈希等信息。"
            ),
            func=lambda product_code: trace_stages_impl(db_session, product_code),
        ),
        StructuredTool.from_function(
            name="blockchain_verify",
            description=(
                "验证商品溯源链的区块链完整性。"
                "检查哈希链条是否连续、数据是否被篡改。"
                "返回验证结果和问题列表（如有）。"
            ),
            func=lambda product_code: blockchain_verify_impl(db_session, product_code),
        ),
        # 统计工具
        StructuredTool.from_function(
            name="stats_summary",
            description=("获取系统商品状态统计。返回商品总数和各状态分布数量。"),
            func=lambda: stats_summary_impl(db_session),
        ),
        # 用户工具
        StructuredTool.from_function(
            name="user_query",
            description=(
                "查询用户信息，可按用户ID、用户名或角色查询。"
                "返回用户基本信息（不包含敏感数据）。"
                "参数说明："
                "- user_id: 用户ID"
                "- username: 用户名"
                "- role: 用户角色，可选值: super_admin, admin, farmer, logistics, factory, store, auditor"
            ),
            func=lambda user_id=None, username=None, role=None: user_query_impl(
                db_session, user_id, username, role
            ),
        ),
        # 日志工具
        StructuredTool.from_function(
            name="log_search",
            description=(
                "搜索操作日志，可按操作类型、用户名筛选。"
                "返回最多指定数量的最近日志记录。"
                "参数说明："
                "- action: 操作类型，如 create_product, farmer_submit, logistics_submit 等"
                "- username: 用户名"
                "- limit: 返回数量限制，默认10"
            ),
            func=lambda action=None, username=None, limit=10: log_search_impl(
                db_session, action, username, limit
            ),
        ),
    ]

    return tools
