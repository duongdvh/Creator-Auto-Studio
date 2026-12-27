# TEST_REPORT — Creator Auto Studio V1.1

Ngày bàn giao: 2026-12-27 (UTC+07:00). Phạm vi: skeleton chạy Windows local, chưa phải bản production hoặc được duyệt tích hợp MXH.

## Kết quả xác minh trên GitHub Actions — PASS

**Windows CI run [52097450254](https://github.com/duongdvh/Creator-Auto-Studio/actions/runs/52097450254)**, commit mã nguồn/CI `00fd8c9330bc5affadc1baca4bdf1c50b0d79f51`, đã kết thúc thành công ngày 2026-12-27.

| Bước | Kết quả thực tế |
|---|---|
| Cài Python 3.12 và kiểm tra phụ thuộc | PASS — No broken requirements found |
| FFmpeg/ffprobe, libass/subtitles và libx264 | PASS |
| Python compileall + Node static checks | PASS — 85 ID DOM, 149 khóa dịch |
| Unit/integration | PASS — 13 test được thu thập, 12 test đạt, 1 skip có chủ đích (chỉ dành cho non-Windows) |
| Windows DPAPI | PASS — credential giả được mã hóa, giải mã, không xuất plaintext |
| FFmpeg render cơ bản và trộn ảnh/intro/outro/audio | PASS — kiểm tra ZIP và ffprobe 720×1280 |
| Chromium smoke, server loopback thật | PASS — tạo draft, render, tải ZIP, schedule và đổi ngôn ngữ |
| Runtime dependency audit | PASS — No known vulnerabilities found tại thời điểm chạy |

Kiểm tra sao chép lên GitHub: tất cả 37/37 file của commit đã khớp blob SHA và bytes với mã nguồn cục bộ. Đây là **kết quả CI của skeleton**, không phải chứng nhận production, không phải kiểm tra tài khoản thật hay tích hợp API MXH. Không có API key thật được dùng. Những mục BLOCKED bên dưới ghi lịch sử môi trường làm việc cục bộ trước CI; kiểm thử cloud Windows ở trên đã bổ sung bằng chứng runtime.


## Truy vết yêu cầu trước CI (lịch sử)

| Yêu cầu | Đáp ứng trong mã nguồn | Trạng thái xác minh |
|---|---|---|
| Flask/HTML/CSS/JS localhost | backend/app.py, config.py, frontend/ | Kiểm tra tĩnh; runtime chưa chạy |
| i18n Việt và cấu trúc mở rộng | i18n/vi.json + en.json | PASS kiểm tra JSON/khóa dịch |
| Skills Engine + hai skill | backend/skills_engine.py, skills/ | PASS cấu trúc & meta; test Python chưa chạy |
| Vault DPAPI | backend/vault.py | Cài đặt trực tiếp DPAPI current-user; cần kiểm thử Windows |
| FFmpeg | backend/video_pipeline.py | Mã lệnh thật, cần xác minh render thực tế |
| Scheduler | backend/scheduler.py, storage.py | Cài đặt persistent, jitter, recovery, quick kit; test Python chưa chạy |
| Logger | backend/logger.py | Mã log sự kiện; cần chạy thử |
| MIT + ghi chú BYOK/MXH | LICENSE | PASS đối chiếu copyright và phần MIT, ghi chú riêng |
| USER_GUIDE đủ 7 mục | USER_GUIDE.md | PASS kiểm tra cấu trúc; có bảng 20 test thủ công |
| Stub rõ ràng | backend/providers.py, API_INTEGRATION.md | Review mã: không có lời gọi HTTP provider |
| Launcher | start.bat, requirements.txt, test.bat | Có file và hướng dẫn; chưa chạy cài dependency |

Nguồn bàn giao PROJECT_HANDOFF.md đọc qua toàn bộ 76 dòng có sẵn; bản đó kết thúc ở phần MIT của mục 5, không có mục 6 hiển thị. Bảy mục hướng dẫn lấy từ yêu cầu trực tiếp của người dùng.

## Những kiểm tra tại môi trường làm việc trước CI (lịch sử)

| Kiểm tra | Kết quả | Bằng chứng |
|---|---|---|
| `node --check frontend/app.js` | PASS | Node v26.13.0 hoàn thành với exit code 0 |
| `node tests/static_check.mjs` | PASS | 85 ID DOM duy nhất, 149 khóa dịch vi/en đồng nhất, liên kết label và ID tĩnh, 2 metadata skill, loopback config, LICENSE và 7 mục guide |
| Rà luồng dữ liệu nhạy cảm | Review tĩnh | Vault không có GET secret; preset whitelist; không gọi API bên ngoài; không ghi key vào log; dữ liệu runtime ngoài repo |
| Đóng gói | PASS (bản ZIP V1.1 trước khi sửa lỗi) | Kiểm tra danh mục và đối chiếu byte/hash các file bên trong ZIP với nguồn |
| Browser smoke (Edge headless, backend fixture riêng tư) | BLOCKED | Trình duyệt không khởi động do quyền EdgeUpdate / named pipe / GPU/cache trong sandbox; không có bằng chứng UI đã chạy thực tế |
| Python runtime | BLOCKED | Lệnh python, py không có trên PATH; không tải được Python qua mạng trong môi trường bàn giao |
| FFmpeg runtime | BLOCKED | ffmpeg không có trên PATH |
| Python dependency audit | NOT RUN | Không có Python/pip để cài và audit dependency |
| Bài đăng thật / phí AI | NOT RUN, ngoài phạm vi | AI mock và adapter stub; không dùng key thật, không gọi network, không đăng MXH |

Không báo PASS cho test chưa chạy. Không yêu cầu người dùng tắt bảo mật để kiểm thử.

## Test tự động để chạy sau khi cài

Chạy từ thư mục chứa start.bat sau lần cài phụ thuộc đầu tiên:

```powershell
.\.venv\Scripts\python.exe -m compileall -q backend tests
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Hoặc nhấp đúp test.bat. Suite dùng TemporaryDirectory, không dùng dữ liệu thật, không gửi mạng. Các test bao gồm:
1. Host/Origin/CSRF và route UI/i18n.
2. CRUD skill, ID trùng/path traversal, disabled, lịch sử snapshot.
3. Sửa job, thiếu FFmpeg báo 503.
4. Batch jitter + fallback API + xác nhận thủ công, không trùng.
5. Missed persist qua mở lại app, requeue và cancel.
6. Preset whitelist, route không đọc secret.
7. Windows DPAPI lưu/giải mã credential giả, không plaintext trong file hoặc response, xóa.
8. Non-Windows fail closed (chỉ chạy ở hệ điều hành không phải Windows).
9. Validate asset path, duration, font family và SRT.
10. Render FFmpeg thật và kiểm tra ZIP (skip nếu thiếu FFmpeg).

Chỉ đánh dấu sẵn sàng chạy thử nhóm sau khi mọi test phù hợp Windows PASS và thực hiện T01–T20 trong USER_GUIDE.md. Nếu có SKIP FFmpeg/DPAPI trên máy đích, chưa hoàn thành kiểm thử tương ứng.

## Giới hạn V1.1 và quyết định kỹ thuật

- Chọn Flask + Waitress, SQLite, trực tiếp Windows DPAPI qua ctypes. Không thêm keyring vì DPAPI đáp ứng đúng Windows và giảm dependency.
- Port cố định 8765, chỉ loopback; một instance/thiết bị, không đăng nhập multi-user. Người dùng phải cách ly máy Windows và không chia sẻ dashboard qua mạng.
- Mock text, không TTS/ASR/AI animation/ảnh, không provider network/OAuth, không API verify. Việc tạo nội dung/đăng thực tế do người dùng kiểm soát.
- Jitter dùng để phân bổ việc, không né kiểm soát nền tảng. Missed cần review/requeue, không tự đăng bù.
- Render một job đồng thời; subtitle đơn giản theo đoạn text, không căn lời tự động. Mặc định 720x1280; cần xem trước output.
- UI liệt kê tối đa 200 job ưu tiên chưa lên lịch, 300 mục lịch ưu tiên đang xử lý, 200 dòng log; dữ liệu lịch/job vẫn được giữ trong SQLite. Chưa có phân trang, dọn video tự động hoặc multi-device sync.
- Không có installer .exe, Windows Service, automatic update, account management nhiều user, OAuth refresh hoặc API thật. Chưa pin toàn bộ dependency chuyển tiếp; kiểm thử bản cài và kiểm toán dependency trước khi phát hành rộng.


## Bổ sung khi đăng kho mã nguồn

- Sửa lỗi trạng thái đã render bị mất khi lưu không thay nội dung, trạng thái khóa job theo DB, thứ tự ưu tiên lịch, artifact rỗng/mất khi schedule/requeue, lỗi refresh giao diện, guard request, ZIP atomically replaced.
- Bổ sung 3 test hồi quy (không đổi nội dung, artifact lỗi và trộn asset FFmpeg), non-ASCII token, settings whitelist, cùng smoke test Chromium kết nối server thật.
- GitHub Actions Windows: kiểm tra Python 3.12, FFmpeg/libass/libx264/ffprobe, DPAPI, Node static, browser smoke, pip-audit. [Xem kết quả workflow thực tế](https://github.com/duongdvh/Creator-Auto-Studio/actions); không giả định PASS nếu chưa có run thành công.
- Trên máy làm việc, đường dẫn Python được phát hiện nhưng quyền chạy từ workspace bị hạn chế, FFmpeg không có trên PATH. Vì vậy kiểm thử Python/DPAPI/FFmpeg cần xác minh bằng CI hoặc máy người dùng.
- Đã chạy lại node --check và static_check.mjs sau sửa lỗi: PASS 85 ID, 149 khóa dịch.
