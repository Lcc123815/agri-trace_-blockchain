"""
新版溯源系统主应用 - 链式二维码流程
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, Response, RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from sqlalchemy import inspect, text
from passlib.context import CryptContext

from backend.models import (
    AISetting,
    Base,
    FeishuSetting,
    SessionLocal,
    User,
    UserRole,
    engine,
)
from backend.routers import (
    auth,
    product_admin,
    trace,
    user_admin,
    logs,
    farmer,
    logistics,
    factory,
    store,
    approval,
    system_settings,
    blockchain_admin,
)


# 创建数据库表
Base.metadata.create_all(bind=engine)
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")


def ensure_schema_updates():
    """
    2026-03-12
    当前项目还没有正式迁移系统，新增字段需要在启动时补齐。
    这里只做最小增量补列，避免老库直接跑新代码时报缺字段。

    注意：不能复用缓存的 inspector。
    某些 SQLite 场景下，前面刚补过列，旧 inspector 仍可能返回过期结果，
    导致后续再次执行同名 ALTER TABLE，触发 duplicate column name。
    """
    column_updates = {
        "users": [("avatar_url", "VARCHAR(255)")],
        "user_profile_change_requests": [("avatar_url", "VARCHAR(255)")],
        "onboarding_applications": [("avatar_url", "VARCHAR(255)")],
        "products_v2": [
            ("scan_count", "INTEGER NOT NULL DEFAULT 0"),
            ("trace_view_count", "INTEGER NOT NULL DEFAULT 0"),
        ],
        "system_settings": [
            ("system_logo_url", "VARCHAR(255)"),
            ("qr_logo_url", "VARCHAR(255)"),
            ("service_model_name", "VARCHAR(128)"),
            ("service_model_provider", "VARCHAR(64)"),
            ("service_model_base_url", "VARCHAR(255)"),
            ("service_model_api_key", "VARCHAR(255)"),
            ("service_knowledge_base", "TEXT"),
            ("feishu_webhook_url", "VARCHAR(512)"),
            ("feishu_webhook_secret", "VARCHAR(128)"),
            ("feishu_push_enabled", "BOOLEAN NOT NULL DEFAULT 0"),
            ("feishu_app_id", "VARCHAR(128)"),
            ("feishu_app_secret", "VARCHAR(256)"),
            ("feishu_channel_enabled", "BOOLEAN NOT NULL DEFAULT 0"),
        ],
    }

    with engine.begin() as conn:
        for table_name, columns in column_updates.items():
            inspector = inspect(conn)
            if not inspector.has_table(table_name):
                continue

            for column_name, column_type in columns:
                existing_columns = {
                    column["name"] for column in inspect(conn).get_columns(table_name)
                }
                if column_name in existing_columns:
                    continue
                conn.execute(
                    text(
                        f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}"
                    )
                )


def ensure_default_users():
    """
    2026-03-15
    当前启动页会展示默认测试账号，所以后端启动时必须保证这些账号真实存在。
    这里按“缺谁补谁”的方式初始化，避免用户第一次运行就看到 401，
    也避免覆盖已经改过密码或资料的现有账号。
    """
    default_users = [
        (
            "admin",
            "123123",
            UserRole.SUPER_ADMIN,
            "系统管理员",
            "平台管理中心",
            "13800000000",
        ),
        ("farmer01", "123123", UserRole.FARMER, "张三", "示范种植基地", "13800000001"),
        (
            "logistics01",
            "123123",
            UserRole.LOGISTICS,
            "李四",
            "顺丰冷链",
            "13800000002",
        ),
        ("factory01", "123123", UserRole.FACTORY, "王五", "鲜果加工厂", "13800000003"),
        ("store01", "123123", UserRole.STORE, "赵六", "社区生鲜店", "13800000004"),
    ]

    db = SessionLocal()
    try:
        existing_users = {
            user.username: user
            for user in db.query(User)
            .filter(User.username.in_([item[0] for item in default_users]))
            .all()
        }

        for (
            username,
            password,
            role,
            real_name,
            company_name,
            contact_phone,
        ) in default_users:
            existing = existing_users.get(username)
            if existing is None:
                db.add(
                    User(
                        username=username,
                        password_hash=pwd_context.hash(password),
                        role=role,
                        real_name=real_name,
                        company_name=company_name,
                        contact_phone=contact_phone,
                        is_active=True,
                    )
                )
                continue

            # 如果历史库里是 bcrypt 等不稳定哈希，自动把“默认测试账号”迁移到当前算法。
            if not (existing.password_hash or "").startswith("$pbkdf2-sha256$"):
                existing.password_hash = pwd_context.hash(password)
                if not existing.is_active:
                    existing.is_active = True
                db.add(existing)
        db.commit()
    finally:
        db.close()


ensure_schema_updates()
ensure_default_users()

app = FastAPI(title="Agricultural Traceability System - QR Chain")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

"""
2026-03-15
把运行时生成文件（上传文件、二维码）收敛到 backend 目录内：
- 物理路径：backend/uploads、backend/qrcodes
- 对外 URL：仍保持 /uploads、/qrcodes 不变（数据库里通常也存 uploads/...、qrcodes/...）

同时为历史/脚本兼容，尽量在项目根目录创建同名软链接（uploads、qrcodes）指向 backend 下目录，
避免旧路径失效。若根目录已存在真实目录，则不做破坏性迁移，只保留现状并继续使用 backend 目录写入。
"""
backend_dir = Path(__file__).resolve().parent
upload_dir = backend_dir / "uploads"
upload_dir.mkdir(parents=True, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=str(upload_dir)), name="uploads")

qrcode_dir = backend_dir / "qrcodes"
qrcode_dir.mkdir(parents=True, exist_ok=True)
app.mount("/qrcodes", StaticFiles(directory=str(qrcode_dir)), name="qrcodes")

project_root = backend_dir.parent
for legacy_name, target in (("uploads", upload_dir), ("qrcodes", qrcode_dir)):
    legacy_path = project_root / legacy_name
    if legacy_path.exists():
        continue
    try:
        legacy_path.symlink_to(target, target_is_directory=True)
    except Exception:
        # 软链接失败不影响服务运行（例如权限/文件系统不支持）。
        pass


"""
2026-03-15
静态资源目录必须使用“基于文件位置”的绝对路径，避免依赖启动时的 cwd：
- 从项目根目录启动：cwd=.../Prompt_Traceability_System
- 从 backend 目录启动：cwd=.../Prompt_Traceability_System/backend
如果仍用相对路径 `backend/static`，后者会错误落到 `backend/backend/static`，导致首页找不到构建产物。
"""
static_root_dir = backend_dir / "static"
static_root_dir.mkdir(parents=True, exist_ok=True)
admin_dist_dir = static_root_dir / "admin"
worker_dist_dir = static_root_dir / "work"
h5_dist_dir = static_root_dir / "h5"

# 兼容 uni-app/H5 tabBar 静态资源（/static/*）
worker_static_dir = worker_dist_dir / "static"
fallback_worker_static = backend_dir.parent / "frontend" / "worker" / "static"
if not worker_static_dir.exists() and fallback_worker_static.exists():
    worker_static_dir = fallback_worker_static

if worker_static_dir.exists():
    app.mount(
        "/static", StaticFiles(directory=str(worker_static_dir)), name="worker-static"
    )


def serve_spa(build_dir: Path, full_path: str = ""):
    """
    2026-03-15
    生产环境尽量简化成“后端进程 + 已构建静态资源”这一套，不再强依赖额外网关。
    这里统一处理前端深链接和静态资源回退，避免 `/admin/login` 这类刷新直接 404。
    """
    relative_path = full_path.strip("/")
    if relative_path:
        target_file = build_dir / relative_path
        if target_file.is_file():
            if target_file.suffix == ".js":
                text = target_file.read_text(encoding="utf-8")
                text = text.replace("https://your-domain.com", "")
                return Response(content=text, media_type="text/javascript")
            return FileResponse(target_file)
    index_file = build_dir / "index.html"
    if index_file.is_file():
        """
        2026-03-15
        兼容部分前端构建产物把静态资源写成绝对路径 `/assets/...` 的情况：
        - 当应用部署在 `/admin`、`/work` 这类子路径下，浏览器会去请求根路径的 `/assets/...`
        - 后端会把它当成 SPA 深链接回退，返回 index.html，导致模块脚本 MIME 变成 text/html

        这里在返回 index.html 时，按子应用前缀把 `"/assets/` 重写成 `"/{prefix}/assets/`，
        避免必须重新构建才能访问。
        """
        prefix = ""
        if build_dir == admin_dist_dir:
            prefix = "/admin"
        elif build_dir == worker_dist_dir:
            prefix = "/work"

        if not prefix:
            return FileResponse(index_file)

        html = index_file.read_text(encoding="utf-8")
        html = html.replace('"/assets/', f'"{prefix}/assets/')
        return HTMLResponse(content=html)
    build_dir_display = str(build_dir)
    return HTMLResponse(
        status_code=503,
        content=f"""<!doctype html>
<html lang="zh-CN">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width,initial-scale=1" />
    <title>前端未构建</title>
    <style>
      body {{ font-family: ui-sans-serif, system-ui, -apple-system, Segoe UI, Roboto, Helvetica, Arial; margin: 0; background: #0b0b0c; color: #e8e8ea; }}
      .wrap {{ max-width: 720px; margin: 56px auto; padding: 0 20px; }}
      .card {{ background: rgba(255,255,255,.06); border: 1px solid rgba(255,255,255,.12); border-radius: 14px; padding: 18px 16px; }}
      h1 {{ font-size: 18px; margin: 0 0 8px; }}
      p {{ margin: 8px 0; line-height: 1.55; color: rgba(232,232,234,.88); }}
      code {{ background: rgba(255,255,255,.08); padding: 2px 6px; border-radius: 8px; }}
      a {{ color: #9ad1ff; text-decoration: none; }}
      a:hover {{ text-decoration: underline; }}
      .links a {{ display: inline-block; margin-right: 12px; }}
    </style>
  </head>
  <body>
    <div class="wrap">
      <div class="card">
        <h1>前端未构建（找不到 index.html）</h1>
        <p>当前查找目录：<code>{build_dir_display}</code></p>
        <p>先执行：<code>bash scripts/deploy_static.sh</code>，再访问下面入口：</p>
        <p class="links">
          <a href="/admin">管理端 /admin</a>
          <a href="/work">工作人员端 /work</a>
          <a href="/">H5 /</a>
        </p>
        <p>API 文档：<a href="/docs">/docs</a></p>
      </div>
    </div>
  </body>
</html>""",
    )


# 注册路由
app.include_router(auth.router)  # 认证
app.include_router(product_admin.router)  # 管理员商品管理
app.include_router(farmer.router)  # 农户
app.include_router(logistics.router)  # 运输方
app.include_router(factory.router)  # 工厂
app.include_router(store.router)  # 商店
app.include_router(trace.router)  # 溯源链
app.include_router(user_admin.router)  # 用户管理
app.include_router(logs.router)  # 操作日志
app.include_router(approval.router)  # 审核与入驻
app.include_router(system_settings.router)  # 系统配置
app.include_router(blockchain_admin.router)  # 区块链看板


@app.get("/admin", include_in_schema=False)
@app.get("/admin/{full_path:path}", include_in_schema=False)
def serve_admin_frontend(full_path: str = ""):
    return serve_spa(admin_dist_dir, full_path)


# 管理端前端路由（历史原因可能直接落在根路径）
@app.get("/login", include_in_schema=False)
def redirect_admin_login():
    """
    2026-03-15
    管理端构建使用 `/admin/` 作为 base，直接访问 `/login` 会导致路由基准不一致。
    这里重定向到 `/admin/login`，确保前端路由正确工作。
    """
    return RedirectResponse(url="/admin/login")


@app.get("/mobile-access", include_in_schema=False)
def redirect_admin_mobile_access():
    return RedirectResponse(url="/admin/mobile-access")


@app.get("/work", include_in_schema=False)
@app.get("/work/{full_path:path}", include_in_schema=False)
def serve_worker_frontend(full_path: str = ""):
    return serve_spa(worker_dist_dir, full_path)


def resolve_shared_asset(path: str) -> Path | None:
    """
    2026-03-15
    兼容构建产物把静态资源写成绝对路径 `/assets/...` 的情况。
    /admin、/work、/ 的构建产物可能共用这个前缀，但实际文件在各自的 build 目录下。
    这里按“存在即返回”的策略依次尝试，避免落到 SPA 回退返回 HTML 导致 MIME 报错。
    """
    candidates = [
        admin_dist_dir / "assets" / path,
        worker_dist_dir / "assets" / path,
        h5_dist_dir / "assets" / path,
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return None


@app.get("/assets/{asset_path:path}", include_in_schema=False)
def serve_shared_assets(asset_path: str):
    target = resolve_shared_asset(asset_path)
    if target is None:
        # 不走 SPA 回退，直接 404，避免浏览器把 HTML 当模块脚本解析。
        raise HTTPException(status_code=404, detail="asset not found")
    if target.suffix == ".js":
        text = target.read_text(encoding="utf-8")
        text = text.replace("https://your-domain.com", "")
        return Response(content=text, media_type="text/javascript")
    return FileResponse(target)


@app.get("/")
def root():
    return serve_spa(h5_dist_dir)


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/{full_path:path}", include_in_schema=False)
def serve_h5_frontend(full_path: str):
    return serve_spa(h5_dist_dir, full_path)
