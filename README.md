# Creator Auto Studio

**Tiếng Việt** · [English](README.en.md)

[![Windows CI](https://github.com/duongdvh/Creator-Auto-Studio/actions/workflows/windows-ci.yml/badge.svg)](https://github.com/duongdvh/Creator-Auto-Studio/actions/workflows/windows-ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**Ứng dụng tạo video ngắn và điều phối lịch đăng đa nền tảng chạy cục bộ trên Windows.** Một dashboard nhẹ để quản lý AI skills, xem prompt, biên tập kịch bản, render video dọc bằng FFmpeg, giữ khóa BYOK bằng Windows DPAPI và chuẩn bị gói đăng nhanh cho YouTube, Facebook và TikTok.

> V1.1 là skeleton mã nguồn mở đang được kiểm chứng. Kịch bản AI dùng mock cục bộ; tích hợp OAuth, gọi AI thật, TTS/ASR và đăng bài qua API MXH là stub/chưa có. Không có chức năng auto-click, cookie bot hay tự động đăng bài thật. Không cần mua gói phần mềm; chi phí API (khi có tích hợp), VPS, Internet và tài sản bên thứ ba do người dùng chịu.

## Nội dung

- [Tính năng](#tính-năng)
- [Yêu cầu môi trường](#yêu-cầu-môi-trường)
- [Cài đặt và khởi động](#cài-đặt-và-khởi-động)
- [Hướng dẫn sử dụng](#hướng-dẫn-sử-dụng)
- [Bảo mật dữ liệu và BYOK](#bảo-mật-dữ-liệu-và-byok)
- [Chạy trên Windows VPS](#chạy-trên-windows-vps)
- [Kiến trúc](#kiến-trúc)
- [Kiểm thử và phát triển](#kiểm-thử-và-phát-triển)
- [Troubleshooting](#troubleshooting)
- [Giấy phép và đóng góp](#giấy-phép-và-đóng-góp)

## Tính năng

| Thành phần | Hiện trạng V1.1 |
|---|---|
| Dashboard | Sáu trang: Tổng quan, Studio, AI Skills, Lịch đăng, Cài đặt/BYOK, Nhật ký |
| Skills Engine | Import/export JSON, tạo/sửa/bật/tắt/nhân bản, chọn 1–2 skill, lưu snapshot lịch sử |
| Prompt | Xem trước nội dung và ước tính token; sinh bản nháp mock không tốn phí AI |
| Video Pipeline | FFmpeg: 720×1280, MP4 H.264/AAC, ảnh/clip, giọng đọc/nhạc local, SRT, intro/outro, font, viền |
| Vault | Mã hóa credential với DPAPI theo Windows user; chỉ báo có/không; không GET secret |
| Scheduler | Batch theo giờ máy Windows, jitter 0–15 phút, SQLite, pending/ready/missed/cancelled/posted do xác nhận |
| Hybrid | Quick Kit thủ công; mode API chưa được tích hợp sẽ chuyển gói nhanh thay vì giả báo thành công |
| Localization | Việt/Anh; có thể mở rộng qua `i18n/*.json` |
| CI | Kiểm tra Windows, DPAPI, FFmpeg, frontend, Chromium và dependency audit |

**Đối tượng:** cá nhân hoặc nhóm 1–3 người làm nội dung có quyền, muốn chia sẻ skill/preset và tự chịu trách nhiệm về tài khoản MXH. Không thiết kế cho dịch vụ công khai hay nhiều người đăng nhập cùng máy.

## Yêu cầu môi trường

| Thành phần | Yêu cầu |
|---|---|
| OS | Windows 10/11 64-bit hoặc Windows Server có desktop còn được hỗ trợ |
| Python | 3.11 trở lên; khuyến nghị 3.12 hoặc 3.13, có pip/venv |
| FFmpeg | Windows build có libx264, AAC, libass/subtitles; nên có ffprobe |
| Trình duyệt | Edge/Chrome/Firefox hiện đại |
| Phần cứng | CPU 4 lõi và 8 GB RAM khuyến nghị để render; SSD có vài GB trống; không bắt buộc GPU |
| Internet | Lúc cài dependencies/FFmpeg và truy cập nền tảng MXH; mock/render không cần AI API |
| Node.js | Tùy chọn cho nhà phát triển kiểm tra JavaScript, không cần khi chạy ứng dụng |

## Cài đặt và khởi động

### 1. Lấy mã nguồn

Chọn **Code → Download ZIP** trên GitHub, giải nén vào thư mục người dùng có quyền ghi. Hoặc từ PowerShell:

```powershell
git clone https://github.com/duongdvh/Creator-Auto-Studio.git
cd Creator-Auto-Studio
```

Nếu tải ZIP, mở thư mục chứa `start.bat` sau khi giải nén; không chạy trực tiếp trong trình xem ZIP.

### 2. Cài Python

Tải từ [python.org/downloads/windows](https://www.python.org/downloads/windows/). Chọn bản ổn định đúng kiến trúc, cài pip/venv và PATH nếu trình cài đặt có tùy chọn. Đóng mở lại terminal. Kiểm tra:

```powershell
py --version
python --version
python -m pip --version
```

Nếu chỉ có lệnh `py` thì dùng `py -3 -m pip --version`. Phải có ít nhất một trong hai lệnh.

### 3. Cài FFmpeg

Mở [FFmpeg Downloads](https://ffmpeg.org/download.html), phần Windows executables, giải nén build phù hợp. Thêm thư mục `bin` chứa `ffmpeg.exe` và `ffprobe.exe` vào **User Path** (giữ nguyên mục PATH khác). Mở lại terminal và kiểm tra:

```powershell
ffmpeg -version
ffmpeg -filters | findstr /I subtitles
ffmpeg -encoders | findstr /I libx264
ffprobe -version
```

Chưa có FFmpeg vẫn dùng được UI/mock/skill, nhưng không render được.

### 4. Chạy lần đầu

Nhấp đúp `start.bat`, hoặc từ thư mục gốc:

```powershell
.\start.bat
```

Launcher tạo `.venv`, cài requirements khi thiếu và mở dashboard. Truy cập **http://127.0.0.1:8765**. Không cần cài Node, Docker hay cơ sở dữ liệu ngoài.

Khởi động thủ công:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m backend.app
```

Thay `py -3` bằng `python` nếu không có py. Dùng thêm `--no-browser` để không tự mở tab. Ctrl+C ở cửa sổ server để dừng; đóng tab không dừng lịch. Chỉ chạy một instance trên port 8765.

## Hướng dẫn sử dụng

### A. Quản lý skill

Đi tới **AI Skills**, thử hai skill mẫu:

- `hoat-hinh-ke-chuyen`: video kể chuyện ngắn, nhân vật nguyên bản.
- `gioi-thieu-cong-cu`: demo công cụ, kiểm chứng tính năng và giới hạn.

Skill gồm `SKILL.md` và `meta.json`. Tạo ID chữ thường/số/dấu gạch nối; sửa Markdown, bật/tắt, nhân bản, test prompt. Xuất JSON để chia sẻ, import với ID mới, không ghi đè tự động. Không nhập dữ liệu riêng hoặc key vào skill.

### B. Tạo video đầu tiên

1. Studio → nhập ý tưởng, chọn 1–2 skill đang bật → **Xem trước Prompt**.
2. Đọc prompt và token ước tính; nhấn **Tạo bản nháp (mock)**. Không gọi AI thật.
3. Sửa script, caption, hashtag cho phù hợp; kiểm chứng nội dung.
4. Cài đặt → mở thư mục asset bằng File Explorer. Chép ảnh/clip, voice, nhạc và font **mà bạn có quyền sử dụng**.
5. Studio → Làm mới asset → chọn file, thời lượng 5–120 giây, font/viền, intro/outro tùy chọn → Render.
6. Xem lại video và phụ đề, rồi tải Quick Kit ZIP.

Gói chứa `video.mp4`, `captions.srt`, `script.txt`, `caption.txt`, `hashtags.txt`, `UPLOAD_LINKS.txt`, `README.txt`. Nếu không có ảnh/clip, dùng nền màu; không có voice/nhạc thì im lặng. Timing SRT đơn giản, không tự nhận dạng/căn giọng nói. Audio gốc từ clip không được lấy tự động.

### C. Quy trình lịch 07:00

- Tối hôm trước: hoàn thiện và review video.
- Cài đặt → đặt giờ mặc định 07:00, jitter 0–15 phút, phương thức Quick và tên gợi nhớ kênh.
- Lịch đăng → chọn **video đã render**, ngày/giờ tương lai theo múi giờ server, các nền tảng → Tạo lịch.
- Khi đến giờ, pending → ready; tải Quick Kit và mở trang upload chính thức. Nếu chọn tự mở tab, trình duyệt chỉ mở trang chứ không tự submit.
- Tự đăng đúng tài khoản và quyền riêng tư, kiểm tra chính sách tài sản/nội dung. Chỉ xác nhận sau khi đã xác minh bài thật.
- Nếu máy ngủ/tắt quá giờ → missed. Kiểm tra gói/bài thực tế, chọn giờ tương lai rồi requeue; không tự đẩy hàng loạt bài bù.
- Jitter là phân bổ khối lượng công việc; không phải cách né quota hoặc quy định chống spam.

| Trạng thái | Ý nghĩa |
|---|---|
| pending | Chờ đến giờ |
| ready | Gói sẵn sàng, **chưa phải bài đã đăng** |
| missed | Quá giờ hoặc thiếu gói; cần xử lý thủ công |
| posted | Người dùng xác nhận đã đăng; chưa có API verification |
| cancelled | Đã hủy |

Một job chỉ có một batch, sau khi lên lịch nội dung khóa để tránh đăng nhầm; tạo job mới nếu cần thay video. Danh sách ưu tiên ready/pending/missed để tránh mục làm việc bị đẩy xuống.

Chi tiết quy trình từng bước: [USER_GUIDE.md](USER_GUIDE.md).

## Bảo mật dữ liệu và BYOK

Dữ liệu mặc định ở:

```text
%LOCALAPPDATA%\CreatorAutoStudio\
├── studio.sqlite3    # Job, lịch, log, settings, prompt (không mã hóa)
├── vault/            # File *.dpapi mã hóa theo user Windows
├── assets/           # Tài sản riêng do người dùng chép vào
├── renders/          # MP4, SRT, caption, ZIP
└── skills/           # Skill local đang dùng
```

**Không commit** thư mục runtime, key, token, cookie, DB hoặc video cá nhân. `.gitignore` chỉ là lớp bảo vệ bổ sung. Bảo vệ Windows account, đường dẫn data và bản sao lưu; DPAPI không bảo vệ nội dung ngoài vault và không chống mã độc chạy dưới chính user. Không chia sẻ dashboard cho user không tin cậy trên cùng máy.

BYOK = Bring Your Own Key. Cài đặt → chọn provider → lưu credential; app chỉ báo trạng thái. Bản này chưa đọc key để gọi AI/MXH; không cần key thật để dùng mock. Nhập **API key hoặc OAuth token chính thức**, không dùng mật khẩu, cookie trình duyệt hay 2FA. Nếu chuyển máy/user hãy nhập lại khóa mới; nếu nghi lộ, thu hồi ở nhà cung cấp.

Xuất preset chỉ có ngôn ngữ, giờ mặc định và jitter. Xuất skill chỉ metadata và Markdown; kiểm tra nội dung trước khi chia sẻ. Không gửi vault hoặc DB lên GitHub. Dừng app trước backup database, lưu bản sao ở nơi riêng có mã hóa.

## Chạy trên Windows VPS

1. Dùng Windows được hỗ trợ và tài khoản riêng có quyền tối thiểu; bật cập nhật bảo mật, firewall, MFA/VPN/gateway thích hợp.
2. Không đổi host từ `127.0.0.1`; không mở inbound port 8765 hoặc reverse proxy công khai. App không có xác thực multi-user.
3. Dùng RDP qua private VPN/RD Gateway hoặc Tailscale có kiểm soát truy cập. Không mở RDP công khai trực tiếp ra Internet.
4. Cài Python/FFmpeg, chạy start.bat trong Windows session của bạn. Kiểm tra:

```powershell
Get-NetTCPConnection -LocalPort 8765 -State Listen |
    Select-Object LocalAddress, LocalPort, OwningProcess
```

Chỉ kỳ vọng `127.0.0.1`. Nếu đã có OpenSSH server riêng tư cấu hình hợp lệ, có thể dùng tunnel từ máy client:

```powershell
ssh -N -L 127.0.0.1:8765:127.0.0.1:8765 USER@PRIVATE_VPS_HOST
```

Thay placeholder bằng thông tin máy bạn; không bỏ xác minh host key hoặc chia sẻ port. Mở localhost:8765 trên client. Đặt timezone đúng, giữ server chạy, nhớ pending quá hạn sẽ missed. [Hướng dẫn VPS và Task Scheduler](USER_GUIDE.md) có chi tiết.

## Kiến trúc

```text
Browser ───> Flask / Waitress (127.0.0.1:8765)
             ├── SQLite: jobs, schedules, settings, logs
             ├── Skills Engine: Markdown/JSON
             ├── DPAPI Vault: Windows user scope
             ├── FFmpeg: local asset + script/SRT + ZIP
             └── Scheduler: Quick Kit; official API stubs
```

| Đường dẫn | Vai trò |
|---|---|
| `backend/app.py` | HTTP API, validation và server loopback |
| `backend/storage.py` | SQLite, trạng thái bền vững |
| `backend/skills_engine.py` | Skill CRUD, prompt preview, snapshot |
| `backend/vault.py` | Mã hóa credential Windows DPAPI |
| `backend/video_pipeline.py` | Render, subtitle, file ZIP |
| `backend/scheduler.py` | Lịch, jitter, phục hồi, requeue |
| `backend/providers.py` | AI mock và điểm nối API thật |
| `backend/logger.py` | Log cục bộ có giới hạn, không ghi raw key |
| `frontend/` | HTML/CSS/JS thuần |
| `i18n/` | JSON Việt/Anh |
| `skills/` | Hai skill mẫu |
| `tests/` | Unit/integration, static check, browser smoke |
| `.github/workflows/` | CI Windows |
| `API_INTEGRATION.md` | Hợp đồng stub & kế hoạch API chính thức |

Dữ liệu đường dẫn khác có thể thiết lập qua biến môi trường `CREATOR_STUDIO_DATA` cho môi trường thử riêng. Không trỏ vào thư mục dùng chung hoặc repo.

## Kiểm thử và phát triển

Sau khi lần đầu khởi động cài dependency, chạy:

```powershell
.\test.bat
```

Hoặc:

```powershell
.\.venv\Scripts\python.exe -m compileall -q backend tests
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
node --check frontend/app.js
node tests/static_check.mjs
```

Các test dùng dữ liệu giả trong thư mục tạm, không thực hiện request AI/MXH. Test FFmpeg/ffprobe cần PATH; DPAPI chạy trên Windows. Nếu SKIP, chưa xác minh hạng mục đó.

Muốn chạy smoke test Chromium và audit dependencies (dev-only), **dừng app thật đang chạy ở port 8765** trước:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe tests/browser_smoke.py
.\.venv\Scripts\python.exe -m pip_audit -r requirements.txt
```

[GitHub Actions](https://github.com/duongdvh/Creator-Auto-Studio/actions) chạy trên mỗi push/PR tới main. Kiểm tra trạng thái và log tại đó; badge chỉ phản ánh kết quả workflow thực tế. Không coi test chưa chạy hoặc skip là pass. [TEST_REPORT.md](TEST_REPORT.md) ghi phạm vi kiểm thử và giới hạn.

## Troubleshooting

| Vấn đề | Cách xử lý |
|---|---|
| Python/py không nhận | Cài bản chính thức, PATH, mở lại terminal |
| pip cài lỗi | Kiểm tra mạng/quyền ghi; dùng .venv riêng |
| Port 8765 bị chiếm | Kiểm tra PID và dùng/đóng phiên app của bạn; không kill process lạ |
| Invalid Host / token | Dùng đúng localhost:8765; reload sau khi server restart |
| FFmpeg không có | Kiểm tra PATH trong console chạy app, mở lại start.bat |
| Render thất bại | Thử nền màu 5 giây, kiểm tra libass/libx264, asset và font; xem Logs |
| Chữ Việt lỗi hoặc lệch tiếng | Font hỗ trợ tiếng Việt; chỉnh script/timing bên ngoài nếu cần |
| DPAPI không lưu được | Dùng Windows user đúng, không có plaintext fallback |
| Lịch missed | Giữ server chạy, kiểm tra timezone, khôi phục gói nếu thiếu rồi requeue |
| API mode chuyển Quick | Hành vi đúng: adapter thật chưa có, không gửi bài API |

## Lộ trình và quy tắc nền tảng

V1.1 chỉ có mock và quick kit. Tích hợp thật cần app được cấp quyền, consent, OAuth/refresh token, quota, xác nhận trạng thái bài đăng, kiểm soát chi phí. Xem [API_INTEGRATION.md](API_INTEGRATION.md) và tài liệu chính thức: [YouTube](https://developers.google.com/youtube/data/reference/rest/v3/videos/insert), [Meta](https://developers.facebook.com/), [TikTok](https://developers.tiktok.com/docs/en/content-posting-api-overview).

Không dùng bot cookie, RPA, giả tương tác, luân phiên tài khoản/key hoặc proxy để vượt hạn chế. Không có cam kết chống khóa tài khoản hoặc kiếm tiền. Khi có cảnh báo, dừng, kiểm tra chính sách và dùng quy trình kháng nghị chính thức.

## Giấy phép và đóng góp

- [MIT License](LICENSE) — Copyright (c) 2026 Creator Auto Studio Contributors.
- Báo lỗi thông thường qua Issues bằng dữ liệu giả, mô tả bước tái hiện và phiên bản. Lỗi bảo mật báo riêng theo [SECURITY.md](SECURITY.md).
- Đóng góp qua fork, nhánh riêng và Pull Request; chạy test trước khi gửi. Tuyệt đối không commit credential hoặc dữ liệu cá nhân.
- [CHANGELOG.md](CHANGELOG.md) ghi thay đổi của bản V1.1.

**Người duy trì repository:** [duongdvh](https://github.com/duongdvh).

