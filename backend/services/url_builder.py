"""
2026-03-12
统一管理二维码落地地址，避免把域名和前端路由写死在各个接口里。
后续如果 uniapp H5、小程序、App 的落地页发生变化，只改这里，不要在业务路由里散改。
"""
from __future__ import annotations

import os
from urllib.parse import urlencode


MOBILE_APP_BASE_URL = os.getenv(
    "MOBILE_APP_BASE_URL",
    "http://127.0.0.1:9002/work/#",
)


def _join_hash_path(base_url: str, path: str) -> str:
    cleaned_base = base_url.rstrip("/")
    cleaned_path = path if path.startswith("/") else f"/{path}"
    if "#" in cleaned_base:
        head, hash_part = cleaned_base.split("#", 1)
        normalized_hash = hash_part.strip("/")
        if normalized_hash:
            return f"{head}#{normalized_hash}{cleaned_path}"
        return f"{head}#{cleaned_path}"
    return f"{cleaned_base}#{cleaned_path}"


def _page_url(path: str, env_name: str, base_url: str | None = None) -> str:
    override = os.getenv(env_name)
    if override:
        return override
    if base_url:
        return _join_hash_path(f"{base_url.rstrip('/')}/work/#", path)
    return _join_hash_path(MOBILE_APP_BASE_URL, path)


MOBILE_SCAN_BASE_URL = _page_url("/pages/submit/index", "MOBILE_SCAN_BASE_URL")
CONSUMER_TRACE_BASE_URL = os.getenv(
    "CONSUMER_TRACE_BASE_URL",
    "http://127.0.0.1:9002/trace",
)
MOBILE_ONBOARDING_BASE_URL = _page_url("/pages/onboarding/index", "MOBILE_ONBOARDING_BASE_URL")


def build_stage_qr_url(product_code: str, stage: str, base_url: str | None = None) -> str:
    """生成业务角色扫码后的移动端落地地址。"""
    base = _page_url("/pages/submit/index", "MOBILE_SCAN_BASE_URL", base_url=base_url)
    return _append_query(
        base,
        {"product_code": product_code, "stage": stage},
    )


def build_consumer_trace_url(product_code: str, base_url: str | None = None) -> str:
    """生成消费者查看溯源详情的落地地址。"""
    base = os.getenv("CONSUMER_TRACE_BASE_URL")
    if not base:
        base = f"{base_url.rstrip('/')}/trace" if base_url else CONSUMER_TRACE_BASE_URL
    return _append_query(
        base,
        {"code": product_code},
    )


def build_onboarding_invite_url(token: str, base_url: str | None = None) -> str:
    """生成公开入驻申请链接。"""
    base = _page_url("/pages/onboarding/index", "MOBILE_ONBOARDING_BASE_URL", base_url=base_url)
    return _append_query(
        base,
        {"token": token},
    )


def _append_query(base_url: str, params: dict[str, str]) -> str:
    separator = "&" if "?" in base_url else "?"
    return f"{base_url}{separator}{urlencode(params)}"
