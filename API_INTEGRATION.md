# API Integration — V1.1 skeleton

## API hiện tại (local)

- `GET /api/bootstrap`: token sửa dữ liệu mỗi phiên server, ngôn ngữ, giờ server.
- `GET /api/overview`, `GET /api/jobs`, `GET /api/jobs/<id>`: trạng thái local.
- `GET/POST /api/skills`, `PUT /api/skills/<id>`: bundle metadata + Markdown; POST yêu cầu ID mới.
- `POST /api/preview`: idea và mảng skills (1–2 ID), trả prompt, ước lượng token, snapshot skill.
- `POST /api/jobs`: tạo mock draft, không network; `PUT /api/jobs/<id>`: lưu script/caption/hashtags.
- `GET /api/assets`: chỉ danh sách asset hợp lệ trong data folder. Không có upload/path tự do.
- `POST /api/jobs/<id>/render`: nhận duration, visual, voice, music, intro, outro, font, font_name, border; xử lý thread, status 202. GET video/pack phục vụ kết quả đã render.
- `GET/POST /api/schedule`: danh sách/lô; POST gồm job_id, time (YYYY-MM-DDTHH:MM theo server), jitter_max 0–15, platforms.
- `POST /api/schedule/<id>`: action requeue (chỉ missed, time tương lai), confirm (chỉ ready), cancel.
- `GET/PUT /api/settings`, `GET/PUT /api/preset`: cài đặt; preset chỉ cho phép language, default_time, jitter_max.
- `PUT/DELETE /api/vault/<name>`: lưu/xóa khóa; GET secret không tồn tại. Chỉ status presence.
- `GET /api/logs`: log sự kiện và mã lỗi.

Tất cả request thay đổi dùng JSON và header X-App-Token lấy từ bootstrap cùng origin. Server chỉ lắng nghe 127.0.0.1:8765.

## MOCK — AI

Vị trí: `backend/providers.py::draft(idea, skills)`; gọi từ `backend/app.py::create_job`. Nó trả chuỗi mẫu tiếng Việt (script, caption, hashtags). Không lấy key, không gửi link, không phát sinh phí.

Để nối OpenAI/Gemini/Anthropic trong phiên bản sau:
1. Tách adapter provider theo một interface nhỏ nhận prompt đã review, model, giới hạn token, timeout và lựa chọn user. Kiểm tra tài liệu chính thức của model/provider trước khi thêm SDK.
2. User chọn provider, kiểm tra giá/chi phí, xác nhận gửi nội dung ra ngoài. Key chỉ lấy ở backend qua `Vault.get(provider)` ngay trước request HTTPS chính thức, không ghép vào prompt hoặc URL/query/log. Không cho model chạy shell, đọc vault hoặc tự đăng.
3. Yêu cầu output JSON có schema script/caption/hashtags (và mảng scene nếu triển khai). Validate kiểu và giới hạn; từ chối nội dung không hợp lệ. Lưu snapshot, tính phí dựa trên usage trả về thực tế; không suy token ước lượng thành phí chính xác.
4. Thêm TTS/ASR/ảnh/hoạt hình nếu thực sự cần, quyền tài sản, giới hạn request, consent riêng và UI nhập/kiểm chứng. Chỉ phát sinh khi user chủ động chạy; không call lúc mở app.
5. Timeout/401/403/429/quota: báo lỗi sạch, giữ bản nháp, không tự luân phiên key. Không ghi raw response. Chỉ retry theo tài liệu sau khi biết request không bị tính/ghi trùng.

**TTS/ASR:** chưa có. `video_pipeline.py` hỗ trợ audio local và timing SRT đơn giản, không phải forced alignment. Đừng gọi nó là AI voice.

## STUB — Đăng đa nền tảng

Vị trí: `backend/providers.py::publishing_adapter(platform, job)`. Hàm hiện trả supported=False và ghi chú chuyển gói nhanh. `backend/scheduler.py::tick` gọi stub với ID job khi channel mode=api. Dù có token vault, không có HTTP request, không trả ID bài giả.

| Nền tảng | Điểm nối API chính thức | Điều kiện cần thiết |
|---|---|---|
| YouTube | [videos.insert](https://developers.google.com/youtube/data/reference/rest/v3/videos/insert) | Google Cloud project, OAuth user scope upload, consent/quyền kênh, quota; kiểm tra giới hạn public/private và điều khoản API |
| Facebook | [Meta developers](https://developers.facebook.com/), [Meta collection](https://www.postman.com/meta/facebook/documentation/r56bjfd/facebook-api) | App, Page hợp lệ, quyền quản lý Page và token được phép; upload/finish/status theo Graph API version được hỗ trợ; không giả định đăng profile cá nhân |
| TikTok | [Content Posting API](https://developers.tiktok.com/docs/en/content-posting-api-overview) | App đã đăng ký/được duyệt đúng use case, user OAuth scopes; kiểm tra creator info, privacy, consent, audit và trạng thái; nếu không được phép dùng draft/manual phù hợp |

Các nền tảng thay đổi policy, scope, quota và endpoint. Tài liệu trên là điểm bắt đầu, không bảo đảm app đủ điều kiện được duyệt. TikTok có hạn chế với Direct Post và use case; không thay bằng bot browser.

### Thiết kế phần nối thật trong bản tiếp theo

- Thêm OAuth authorization theo từng nền tảng, redirect URI phù hợp với local desktop app và quy tắc provider. PKCE/state khi được yêu cầu, không nhúng client secret bí mật vào bản phân phối; lưu access/refresh token mã hóa theo user và platform/channel, không đưa vào preset.
- Tách consent, metadata, tài khoản đích, lựa chọn privacy ra khỏi event scheduler. Xem lại nội dung trước khi gửi. Chỉ bật publish feature flag khi kiểm thử và có cấp quyền chính thức.
- Adapter trả state chuẩn: unsupported, awaiting_consent, uploading, processing, published, failed, unknown. Không đánh dấu published khi mới upload hoặc finish request; poll trạng thái chính thức trong quota. Nếu API mất kết nối sau khi upload, trạng thái unknown → đối soát thủ công; không gửi lại tự động.
- Lưu provider post/video ID, idempotency key và dấu thời gian trong SQLite. Cần migration schema; trạng thái hiện tại chưa có id provider. Không lưu secret trong DB.
- Scheduler không gọi network trong transaction giữ khóa SQLite; khi nối thật, claim job bằng transaction ngắn rồi xử lý outside, kiểm tra idempotency và lưu state. Nếu thiếu quyền thì fallback quick kit, không dùng API trái phép.
- Đối với API dùng upload location, xác minh URL do provider trả về, HTTPS, giới hạn MIME/size, không fetch link user tùy ý. Xác thực response và không ghi nội dung raw.

### Checklist sandbox/cấp quyền trước khi bật

- [ ] Review chính sách, terms, privacy policy, quota, quyền upload và điều kiện app review.
- [ ] Thử OAuth consent, scope tối thiểu, token expire/revoke, không có plaintext key trong log/file/export.
- [ ] Test đúng kênh và bài riêng tư/draft nếu provider cho phép; không post vào tài khoản người khác.
- [ ] Test retry sau timeout/429/5xx, invalid token, upload thất bại, post status unknown; không duplicate/không đánh dấu thành công giả.
- [ ] Chỉ post khi user có quyền và consent hợp lệ, lưu ID và trạng thái provider.
- [ ] Test mọi đường dẫn quick kit và missed/pending khi API chưa được cấp quyền.

**Không thực hiện:** RPA/cookie bot, proxy/account rotation để vượt hạn chế, tự tương tác, fake engagement, scraping credential, giả mạo đăng thành công. Mọi nền tảng được đối xử theo điều khoản chính thức.

