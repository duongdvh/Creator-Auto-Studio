"""Adapter boundaries. No provider network calls are implemented in V1.1."""
from .config import PLATFORMS


def draft(idea, skills):
    """MOCK: editable sample instead of an AI request; no fee or credential access."""
    story = any(skill["id"] == "hoat-hinh-ke-chuyen" for skill in skills)
    if story:
        script = f"Mở đầu: Cùng khám phá {idea[:200]}.\nCâu chuyện: Một tình huống nhỏ mở ra bài học mới.\nKết: Bạn rút ra điều gì?"
    else:
        script = f"Mở đầu: Hôm nay cùng tìm hiểu {idea[:200]}.\nMinh họa: Thêm thao tác thực tế đã tự kiểm chứng.\nKết: Chia sẻ trải nghiệm của bạn."
    return {"script": script, "caption": idea[:180], "hashtags": "#video #sangtao"}


def publishing_adapter(platform, job):
    """STUB: replace with approved OAuth + official upload/status integration.
    Never mark an API job posted without a confirmed provider ID and result.
    """
    if platform not in PLATFORMS:
        raise ValueError("Unknown platform")
    return {"supported": False, "note": "API chưa kết nối; chuyển sang Gói đăng nhanh."}

