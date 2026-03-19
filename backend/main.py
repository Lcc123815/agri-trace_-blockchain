"""
农产品溯源系统 - 主启动文件
直接运行: python -m backend.main
"""
from __future__ import annotations

import sys
from pathlib import Path

import uvicorn

if __name__ == "__main__":
    """
    2026-03-15
    兼容直接执行 `python backend/main.py` 的场景：
    - 直接执行时，`sys.path[0]` 往往是 `.../backend`，此时 `backend` 包不可见，
      会触发 `ModuleNotFoundError: No module named 'backend'`。
    - 这里把项目根目录（backend 的父目录）加入 sys.path，确保 `backend.*` 可导入。
    - 注意：保持对 `python -m backend.main` 的兼容，不影响现有部署脚本。
    """
    project_root = Path(__file__).resolve().parents[1]
    project_root_str = str(project_root)
    if project_root_str not in sys.path:
        sys.path.insert(0, project_root_str)

    try:
        # 先在主进程导入一次，能更早暴露依赖缺失，并给出更友好的指引。
        import backend.app  # noqa: F401
    except ModuleNotFoundError as exc:
        missing = getattr(exc, "name", "") or str(exc)
        print("\n启动失败：缺少 Python 依赖 ->", missing)
        print("建议：先安装依赖/激活虚拟环境，再启动后端：")
        print("  bash scripts/deploy_static.sh")
        print("  bash scripts/start_backend.sh\n")
        sys.exit(1)

    print("=" * 60)
    print("🚀 启动农产品区块链溯源系统")
    print("=" * 60)
    print("📍 后端地址: http://127.0.0.1:9002")
    print("📍 API文档: http://127.0.0.1:9002/docs")
    print("=" * 60)
    print("\n测试账号:")
    print("  管理员: admin / 123123")
    print("  农户: farmer01 / 123123")
    print("  运输: logistics01 / 123123")
    print("  工厂: factory01 / 123123")
    print("  商店: store01 / 123123")
    print("\n按 Ctrl+C 停止服务器\n")
    print("=" * 60)

    uvicorn.run(
        "backend.app:app",
        host="0.0.0.0",
        port=9002,
        reload=True,
        log_level="info"
    )
