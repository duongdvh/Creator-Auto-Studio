<div align="right">
  <a href="README.md"><img src="https://img.shields.io/badge/Tiếng_Việt-red" alt="Tiếng Việt"></a>
  <a href="README.en.md"><img src="https://img.shields.io/badge/English-blue" alt="English"></a>
</div>

# Creator Auto Studio

Studio Windows dựng video, AI Skills và quy trình lên lịch xuất bản.


## Demo

<p align="center"><img src="docs/images/creator-release.jpg" width="880" alt="Creator Auto Studio"></p>

Hình bản phát hành có sẵn.

[Mở demo / xem bản phát hành](https://github.com/duongdvh/Creator-Auto-Studio/releases)

## Mục lục

- [Giới thiệu](#giới-thiệu)
- [Tính năng chính](#tính-năng-chính)
- [Công nghệ sử dụng](#công-nghệ-sử-dụng)
- [Yêu cầu hệ thống và cài đặt](#yêu-cầu-hệ-thống-và-cài-đặt)
- [Cách dùng](#cách-dùng)
- [Cấu hình và biến môi trường](#cấu-hình-và-biến-môi-trường)
- [Cấu trúc thư mục](#cấu-trúc-thư-mục)
- [Kiểm thử](#kiểm-thử)
- [Lộ trình](#lộ-trình)
- [Đóng góp](#đóng-góp)
- [Câu hỏi thường gặp](#câu-hỏi-thường-gặp)
- [Giấy phép và liên hệ](#giấy-phép-và-liên-hệ)

## Giới thiệu

Dành cho creator xây nội dung từ prompt, tài nguyên được phép dùng, render cục bộ và điều phối xuất bản.

## Tính năng chính

- Skills, AI draft BYOK, ví dụ local, giọng Gemini và phiên âm tùy chọn.
- FFmpeg render dọc 720×1280, phụ đề, Quick Kit ZIP.
- SQLite, lịch/jitter, xem xét thủ công; adapter YouTube private, Facebook Page Reels và TikTok draft; trạng thái upload khác posted.
- Windows DPAPI, UI Việt/Anh.

## Công nghệ sử dụng

Python 3.11+, Flask, Waitress, SQLite, FFmpeg, PyInstaller, Windows DPAPI.

## Yêu cầu hệ thống và cài đặt

Windows x64: tải EXE từ Releases nếu có; xem [QUICK_START_EXE.md](QUICK_START_EXE.md). Mã nguồn cần Python 3.11+, Git. PowerShell:

```powershell
git clone https://github.com/duongdvh/Creator-Auto-Studio.git
cd Creator-Auto-Studio
.\start.bat
```

Mở http://127.0.0.1:8765/. Windows VPS có thể dùng phiên desktop/RDP riêng; không mở API loopback ra Internet.

## Cách dùng

Chọn hoặc tạo skill, duyệt draft, chọn tài nguyên hợp lệ, render, đặt lịch, kiểm tra trạng thái và xác nhận xuất bản. Đọc [USER_GUIDE.md](USER_GUIDE.md) và [API_INTEGRATION.md](API_INTEGRATION.md).

## Cấu hình và biến môi trường

`CREATOR_STUDIO_DATA` tùy chọn, mặc định `%LOCALAPPDATA%\CreatorAutoStudio`. Server `127.0.0.1:8765`. API key/OAuth nhập qua giao diện/vault DPAPI, không ghi vào repo; cần quyền thật từ provider. Dùng tài nguyên có quyền và xem trạng thái trên nền tảng khi upload unknown/failed.

## Cấu trúc thư mục

- `desktop.py`
- `backend/`
- `frontend/`
- `i18n/`
- `skills/`
- `tests/`
- `QUICK_START_EXE.md`
- `API_INTEGRATION.md`
- `SECURITY.md`
- `THIRD_PARTY.md`

## Kiểm thử

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Lộ trình

[CẦN BỔ SUNG] — lộ trình chính thức chưa xác nhận.

## Đóng góp

Hướng dẫn `CONTRIBUTING.md`: [CẦN BỔ SUNG]. Mở issue hoặc PR, giữ phạm vi nhỏ, kiểm tra thay đổi, không commit token hoặc dữ liệu riêng tư.

## Câu hỏi thường gặp

**Có tự đăng thành công mọi nền tảng không?** Không; phụ thuộc token/scope và xử lý nhà cung cấp. Uploaded/private/draft không đồng nghĩa posted.

## Giấy phép và liên hệ

Xem điều khoản và phạm vi trong [LICENSE hiện có](LICENSE). Tài liệu này không thay đổi giấy phép hoặc quyền đối với tài nguyên.

Chủ repo / liên hệ: [@duongdvh](https://github.com/duongdvh). Báo lỗi tại [Issues](https://github.com/duongdvh/Creator-Auto-Studio/issues).

**Tài liệu chi tiết trước lần chuẩn hóa:** [README.md](https://github.com/duongdvh/Creator-Auto-Studio/blob/14373fba451f5842e6f5a3364cad007099cb7ff6/README.md). Giữ liên kết để tra cứu hướng dẫn nâng cao và quy tắc cũ; kiểm tra lại nếu mã nguồn thay đổi.
