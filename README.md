<p align="right"><a href="./README.md"><img alt="Tiếng Việt" src="https://img.shields.io/badge/VN-Ti%E1%BA%BFng%20Vi%E1%BB%87t-138c78?style=for-the-badge"></a> <a href="./README.en.md"><img alt="English" src="https://img.shields.io/badge/EN-English-355d91?style=for-the-badge"></a></p>

# Creator Auto Studio
<p align="center"><strong>Studio Windows dựng video, quản lý AI skills và kế hoạch xuất bản.</strong></p>
<p align="center">[Mở ứng dụng / Bản phát hành](https://github.com/duongdvh/Creator-Auto-Studio/releases/latest) · [GitHub](https://github.com/duongdvh/Creator-Auto-Studio)</p>
<p align="center"><img src="docs/images/creator-release.jpg" width="880" alt="Creator Auto Studio"></p>
<p align="center"><sub>Ảnh trang GitHub Releases, không phải giao diện ứng dụng.</sub></p>

| Điểm nổi bật | Nội dung |
|---|---|
| 01 | FFmpeg offline |
| 02 | AI skills và BYOK |
| 03 | Windows EXE Releases |

---


**Tiếng Việt** · [English](README.en.md)

[![Windows CI](https://github.com/duongdvh/Creator-Auto-Studio/actions/workflows/windows-ci.yml/badge.svg)](https://github.com/duongdvh/Creator-Auto-Studio/actions/workflows/windows-ci.yml) [![MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Ứng dụng desktop local-first để tạo video ngắn, tổ chức AI Skills, render video dọc và lên lịch gửi nội dung YouTube, Facebook Page, TikTok. V1.3 tích hợp sẵn FFmpeg để render offline, tiếp tục hỗ trợ API thật theo BYOK, không có phí mua phần mềm.


![Ảnh chụp trang GitHub Releases của Creator Auto Studio phiên bản 1.3.0](docs/images/creator-release.jpg)

*Ảnh chụp trang phát hành, không phải ảnh giao diện ứng dụng.* Creator Auto Studio chạy trên Windows; không có bản demo web công khai được xác minh. Bản phát hành có FFmpeg đi kèm, còn API AI và đăng bài thật cần tài khoản, cấu hình và xác nhận phù hợp. Có chế độ mẫu cục bộ để bắt đầu.

[Chọn bản phát hành](https://github.com/duongdvh/Creator-Auto-Studio/releases/latest) · [Chạy từ mã nguồn](#môi-trường-và-cài-mã-nguồn) · [Giới hạn API](API_INTEGRATION.md)

## Tải nhanh bản Windows EXE

**[Tải Creator-Auto-Studio.exe từ Releases](https://github.com/duongdvh/Creator-Auto-Studio/releases/latest)** · [Hướng dẫn EXE Việt/Anh](QUICK_START_EXE.md)

Windows 10/11 x64, không cần Python, Git, Node.js, quyền admin. Tải EXE, nhấp đúp, mở localhost:8765. Giữ console mở. FFmpeg/FFprobe đã tích hợp sẵn, không cần cài thêm, không cần mạng để render offline. Chạy Studio offline hoặc kết nối API tùy ý. Release chỉ được xuất bản khi CI kiểm thử thành công. Bản EXE chưa ký số, kiểm tra SHA256SUMS.txt từ đúng trang release; đừng tắt bảo mật Windows.

## Tính năng

| Thành phần | Nội dung |
|---|---|
| Dashboard | Trạng thái hệ thống, video, lịch, log |
| Skills | Hai mẫu hoạt hình kể chuyện và giới thiệu công cụ; tạo/sửa/bật/tắt/nhân bản, import/export, snapshot |
| AI | Offline miễn phí, OpenAI, Gemini, Claude với prompt preview, JSON và giới hạn đầu ra |
| Audio | Gemini TTS tạo WAV tổng hợp, OpenAI ASR chép lời file ≤25 MB |
| Video | FFmpeg MP4 720x1280 H.264/AAC; nội dung asset có quyền, intro/outro, phụ đề, giọng đọc, nhạc local, font và viền |
| Vault | Windows DPAPI current-user; chỉ hiện presence, không trả secret |
| Scheduler | SQLite, khung giờ chung, jitter 0–15 phút, missed/requeue, Quick Kit hoặc API có xác nhận |
| Official API | YouTube private và Desktop OAuth PKCE; Facebook Page Reel có thể công khai; TikTok inbox draft, status API |
| Desktop/CI | Portable EXE, kiểm tra Windows, DPAPI, FFmpeg, Chromium và dependency audit |
| Ngôn ngữ | Việt/Anh qua i18n |

Không tự động post công khai khi đến giờ. Người dùng phải xác nhận nội dung và tài khoản; không dùng bot cookie, RPA, giả engagement hoặc né hạn chế. Không đảm bảo được duyệt API, kiếm tiền hay không bị khóa tài khoản. Các API cần BYOK, quyền hợp lệ và có thể phát sinh phí. CI không dùng khóa thật hoặc đăng bài.

## Môi trường và cài mã nguồn

Nếu dùng EXE, bỏ qua phần này. Dành cho nhà phát triển: Windows x64, Python 3.11+ (khuyến nghị 3.12), pip/venv, FFmpeg có libx264/AAC/libass, trình duyệt hiện đại; Node.js chỉ cần kiểm tra JS. Khuyến nghị RAM 8 GB, CPU 4 lõi, vài GB SSD trống, mạng để cài dependencies/API.

1. Tải Python ở [python.org](https://www.python.org/downloads/windows/), bật pip/venv và PATH nếu có.
2. Clone repository hoặc Code → Download ZIP, giải nén vào thư mục được phép ghi.

```powershell
git clone https://github.com/duongdvh/Creator-Auto-Studio.git
cd Creator-Auto-Studio
.\start.bat
```

Launcher tạo venv và cài dependency. Truy cập http://127.0.0.1:8765, nhấn Ctrl+C console để dừng. Cài FFmpeg từ Settings hoặc [ffmpeg.org/download.html](https://ffmpeg.org/download.html), Windows build có libass và libx264. Nếu cài thủ công thêm bin vào User PATH, kiểm tra `ffmpeg -version`, `ffmpeg -filters | findstr subtitles`, `ffmpeg -encoders | findstr libx264`. Cài ffprobe nếu phát triển/test. Không cần Docker, database ngoài hoặc Node runtime.

Khởi động thủ công:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m backend.app
```

Thay py -3 bằng python nếu cần. Thêm --no-browser để không tự mở tab. Dữ liệu cũ V1.1 được migrate tự động; sao lưu trước cập nhật.

## Quy trình video & lịch 07:00

1. AI Skills: chọn hoặc tạo skill Markdown + metadata; không đưa key/dữ liệu riêng vào skill. Đổi skill không làm thay đổi snapshot của job cũ.
2. Studio → ý tưởng → 1–2 skill → xem prompt. Chọn offline để thử miễn phí, hoặc provider/model và xác nhận phí API.
3. Biên tập script, caption, hashtag, kiểm tra fact và quyền tài sản. Nếu có Gemini key, tạo TTS từ script tối đa 4.000 ký tự; ghi rõ giọng AI. Nếu có OpenAI key, chọn audio local để ASR, kiểm tra transcript.
4. Copy ảnh/clip/audio/fonts vào folder assets ở Settings, refresh. Chọn duration 5–120 giây; intro/outro mỗi phần 2 giây. Không chọn visual dùng nền trơn; không có audio dùng silence. Subtitle timing là ước tính (không forced alignment).
5. Render, xem MP4 và tải Quick Kit ZIP gồm video, SRT, script, caption, hashtag và upload links.
6. Cài đặt → giờ mặc định 07:00, jitter tối đa 0–15, phương thức theo kênh. Tạo batch ở Lịch đăng. Chỉ giữ app chạy nếu muốn lịch chuyển Ready đúng giờ.
7. Ready: tải Quick Kit hoặc chọn API, xem video và dữ liệu, xác minh tài khoản rồi xác nhận. YouTube upload riêng tư; Facebook Page cần chấp nhận đăng công khai; TikTok draft cần mở inbox để hoàn thiện. Mất kết nối/unknown: đối soát nền tảng, không gửi lại mù.

| Trạng thái | Ý nghĩa |
|---|---|
| pending | Chờ giờ |
| ready | Đến giờ, chưa post |
| missed | Đã bỏ lỡ/thiếu file, có thể requeue với giờ mới |
| uploading / processing | Đang upload hoặc nền tảng xử lý |
| uploaded | Đã tải private/draft; chưa xác nhận công khai |
| posted | API xác nhận đăng hoặc người dùng xác nhận thủ công (đọc note) |
| unknown / failed | Đối soát ở nền tảng, không tự retry |
| cancelled | Đã hủy |

## BYOK & thiết lập API

Đọc **[API_INTEGRATION.md](API_INTEGRATION.md)** cho từng provider, OAuth, quyền cần xin, endpoint và checklist sandbox. Giữ key trên máy người dùng. OpenAI/Gemini/Claude cần project riêng và budget. Model có thể thay đổi; nhập ID model tương thích từ console chính thức. YouTube: tạo Desktop OAuth client JSON, chọn trong Settings rồi đăng nhập Google; app lưu token mã hóa và refresh. Facebook/TikTok: nhập token OAuth do app được duyệt bên ngoài cấp, thay khi hết hạn. Không cung cấp token thật cho tác giả ứng dụng.

## Bảo mật và dữ liệu

`%LOCALAPPDATA%\CreatorAutoStudio`:

- `studio.sqlite3`
- `vault/*.dpapi`
- `assets/`, `renders/`, `skills/`, `tools/`

DB/asset/render/skill không mã hóa mặc định; chỉ vault DPAPI. Dùng Windows account riêng, bảo vệ dữ liệu và sao lưu khi app đã dừng. Không commit keys, client JSON, DB, video hoặc cookie. Preset export chỉ gồm language, default_time, jitter. DPAPI không bảo vệ khỏi mã độc cùng Windows account. Không chạy admin hoặc cho người lạ truy cập localhost.

### VPS

Dùng Windows có desktop, account không admin, cập nhật, firewall, private VPN/RD Gateway và MFA nếu phù hợp. Backend chỉ listen 127.0.0.1:8765, không mở inbound public/RDP Internet. Truy cập phiên RDP riêng hoặc SSH tunnel riêng đã cấu hình an toàn; không cấu hình public reverse proxy. Kiểm tra listener:

```powershell
Get-NetTCPConnection -LocalPort 8765 -State Listen | Select-Object LocalAddress,LocalPort,OwningProcess
```

Đóng tab không dừng scheduler; nếu máy/app offline, quá giờ sẽ missed. Xem [USER_GUIDE.md](USER_GUIDE.md) cho hướng dẫn 7 mục và vận hành nhóm 1–3 người.

## Kiến trúc và phát triển

- `desktop.py`: entrypoint PyInstaller; `backend/app.py`: Flask/Waitress local + validation.
- `backend/remote.py`: AI/TTS/ASR, HTTPS có timeout và không redirect; `oauth.py`: Google PKCE/refresh; `publishing.py`: upload/status.
- `backend/storage.py`: SQLite/migration; `scheduler.py`: lịch, trạng thái; `vault.py`: DPAPI.
- `backend/video_pipeline.py`: FFmpeg; `ffmpeg_setup.py`: download có SHA-256.
- `frontend/`, `i18n/`, `skills/`: UI, dịch, skill data. `tests/`: unit/integration, browser smoke.
- `.github/workflows/windows-ci.yml`: test, audit, build EXE, smoke EXE, publish release + checksum.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
node tests/static_check.mjs
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe tests/browser_smoke.py
```

Không chạy smoke khi app thật đang mở cổng 8765. Kiểm tra [TEST_REPORT.md](TEST_REPORT.md), [Actions](https://github.com/duongdvh/Creator-Auto-Studio/actions). Test giả lập provider, OAuth loopback, DPAPI và FFmpeg thật, không thực hiện yêu cầu tính phí hay bài thật. Build từ nguồn (Windows x64 có MSVC Build Tools/Git): đặt RUNNER_TEMP đến thư mục tạm, chạy `pwsh -File scripts/build_ffmpeg.ps1` rồi PyInstaller như workflow. Workflow còn kiểm thử EXE trên runner Windows mới với PATH giới hạn, dữ liệu mới và proxy ngoài không khả dụng.

## Khắc phục sự cố

| Lỗi | Cách xử lý |
|---|---|
| EXE chưa mở browser | Giữ console, mở http://127.0.0.1:8765. Chờ giải nén lần đầu, kiểm tra checksum |
| Port đã bận | Đóng đúng instance đang chạy, không tắt process lạ |
| FFmpeg không thấy | EXE: tải lại đúng bản v1.3+ và xác minh SHA-256. Mã nguồn: Settings tải bản xác minh hoặc cài build có libx264/libass. |
| API 401/403/429 | Kiểm tra key, scope, approval/billing, quota; không đổi account/proxy để né giới hạn |
| Unknown upload | Dùng provider ID kiểm tra status hoặc mở dashboard chính thức; không retry mù |
| DPAPI | Dùng Windows account đã lưu key; không plaintext fallback |
| Phụ đề/render | Font hỗ trợ tiếng Việt, thử nền trơn 5 giây, xem Log |
| Missed | Kiểm tra giờ máy và nguồn file rồi Requeue |

## Tác giả

[@hackato-duongdvh](https://github.com/hackato-duongdvh)

## Giấy phép và đóng góp

[MIT License](LICENSE), copyright 2026 Creator Auto Studio Contributors. Chi phí BYOK và việc tuân thủ nền tảng thuộc người dùng. FFmpeg/FFprobe được nhúng dưới dạng chương trình GPL riêng biệt, kèm giấy phép và mã nguồn tương ứng trong release. Xem [THIRD_PARTY.md](THIRD_PARTY.md). Các dependency tuân theo giấy phép tương ứng. Xem [SECURITY.md](SECURITY.md), [CHANGELOG.md](CHANGELOG.md). Report bug dùng dữ liệu giả; không gửi secret lên Issues. Maintainer: [duongdvh](https://github.com/duongdvh).



## Quy tắc đặt tên và commit

Những điểm bên dưới ghi nhận cấu trúc hiện có và đề xuất cách thống nhất cho thay đổi mới; không yêu cầu đổi tên tệp hoặc sửa commit cũ.

### Đặt tên

- Giữ `desktop.py`, `backend/`, `frontend/`, `i18n/`, `tests/` và các tên file hiện có. Module/hàm/biến Python mới dùng `snake_case`, lớp `PascalCase`; biến/hàm JavaScript dùng `camelCase`, ID/class HTML-CSS dùng `kebab-case`. Giữ tên/đường dẫn dữ liệu, bản phát hành và cấu hình tương thích.
- Với tệp/thư mục mới, ưu tiên tên mô tả rõ, chữ thường và gạch ngang khi phù hợp với loại dự án; không áp dụng máy móc cho tên framework, file Python hoặc những tên đã có. Đường dẫn phân biệt chữ hoa/thường; khi đổi tên cần sửa mọi tham chiếu.
- Nhánh mới có thể đặt theo mục đích như `feat/mo-ta-ngan` hoặc `fix/mo-ta-ngan`; giữ nguyên nhánh mặc định hiện tại.

### Commit

Lịch sử có sử dụng tiền tố kiểu `feat:`, `fix:`, `docs:`. Với commit mới, ưu tiên `loại: mô tả ngắn` bằng tiếng Anh, ví dụ `feat: add image preview`, `fix: handle empty state`, `docs: clarify setup`. Lịch sử cũ không bắt buộc cùng một kiểu.

- Chỉ đưa một nhóm thay đổi liên quan vào mỗi commit; kiểm tra `git status`, `git diff`, phần đã chọn bằng `git diff --cached` và chạy kiểm tra phù hợp trước khi commit.
- Không commit mật khẩu, token, `.env` thật, dữ liệu riêng tư hoặc file sinh không cần thiết. Khi dùng mã/tài nguyên bên ngoài, kiểm tra giấy phép, giữ thông báo bản quyền và ghi nguồn theo yêu cầu.
- Nếu có đồng tác giả thật sự, chỉ thêm `Co-authored-by: Tên <email>` khi thông tin chính xác và được đồng ý; không sửa tác giả hay viết lại lịch sử đã chia sẻ.
- Trên GitHub dùng **Commit changes…**; trên máy có thể chọn tệp bằng `git add <đường-dẫn>`, xem `git diff --cached`, rồi dùng `git commit -m "Mô tả thay đổi"`. Đẩy lên nhánh đã chọn và tạo pull request khi cần xem lại.

