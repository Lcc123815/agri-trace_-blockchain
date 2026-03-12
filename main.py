"""
农产品溯源系统 - 主启动文件
直接运行: python main.py
"""
import uvicorn

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 启动农产品区块链溯源系统")
    print("=" * 60)
    print("📍 后端地址: http://127.0.0.1:8000")
    print("📍 API文档: http://127.0.0.1:8000/docs")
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
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
