import io
from pathlib import Path

import qrcode
from fastapi.responses import StreamingResponse
from PIL import Image, ImageDraw
from sqlalchemy.orm import Session

from backend.models import SystemSetting


BACKEND_DIR = Path(__file__).resolve().parents[1]
PROJECT_ROOT = BACKEND_DIR.parent


def get_qr_logo_url(db: Session) -> str | None:
    setting = db.query(SystemSetting).order_by(SystemSetting.id.asc()).first()
    if not setting:
        return None
    return (setting.qr_logo_url or "").strip() or None


def resolve_public_file(path: str | None) -> Path | None:
    if not path:
        return None

    candidate = Path(path)
    if candidate.is_file():
        return candidate

    normalized = path.strip().lstrip("/")
    if not normalized:
        return None

    for base_dir in (BACKEND_DIR, PROJECT_ROOT):
        resolved = base_dir / normalized
        if resolved.is_file():
            return resolved

    return None


def build_qrcode_image(data: str, size: int = 10, logo_path: str | None = None) -> Image.Image:
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=size,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)

    image = qr.make_image(fill_color="#111827", back_color="white").convert("RGBA")
    logo_badge = build_logo_badge(logo_path, image.size[0])
    if logo_badge:
        offset = (
            (image.size[0] - logo_badge.size[0]) // 2,
            (image.size[1] - logo_badge.size[1]) // 2,
        )
        image.alpha_composite(logo_badge, offset)
    return image


def build_logo_badge(logo_path: str | None, canvas_width: int) -> Image.Image | None:
    logo_file = resolve_public_file(logo_path)
    if logo_file is None:
        return None

    try:
        logo = Image.open(logo_file).convert("RGBA")
    except Exception:
        return None

    logo_size = max(84, int(canvas_width * 0.24))
    logo.thumbnail((logo_size, logo_size), Image.Resampling.LANCZOS)

    padding = max(10, logo_size // 6)
    badge_size = (logo.width + padding * 2, logo.height + padding * 2)
    badge = Image.new("RGBA", badge_size, (255, 255, 255, 0))

    mask = Image.new("L", badge_size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((0, 0, badge_size[0], badge_size[1]), radius=max(16, padding * 2), fill=255)

    background = Image.new("RGBA", badge_size, (255, 255, 255, 244))
    badge.paste(background, (0, 0), mask)
    badge.alpha_composite(logo, (padding, padding))
    return badge


def save_qrcode_png(data: str, file_path: Path, size: int = 10, logo_path: str | None = None) -> None:
    file_path.parent.mkdir(parents=True, exist_ok=True)
    image = build_qrcode_image(data, size=size, logo_path=logo_path)
    image.save(file_path, format="PNG")


def generate_qrcode(data: str, size: int = 10, logo_path: str | None = None) -> StreamingResponse:
    """生成二维码图片"""
    image = build_qrcode_image(data, size=size, logo_path=logo_path)
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    buf.seek(0)
    return StreamingResponse(buf, media_type="image/png")
