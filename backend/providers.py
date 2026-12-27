"""Offline draft fallback: no keys, network or fees."""



def draft(idea, skills):
    """MOCK: editable sample instead of an AI request; no fee or credential access."""
    story = any(skill["id"] == "hoat-hinh-ke-chuyen" for skill in skills)
    if story:
        script = f"Mở đầu: Cùng khám phá {idea[:200]}.\nCâu chuyện: Một tình huống nhỏ mở ra bài học mới.\nKết: Bạn rút ra điều gì?"
    else:
        script = f"Mở đầu: Hôm nay cùng tìm hiểu {idea[:200]}.\nMinh họa: Thêm thao tác thực tế đã tự kiểm chứng.\nKết: Chia sẻ trải nghiệm của bạn."
    return {"script": script, "caption": idea[:180], "hashtags": "#video #sangtao"}
