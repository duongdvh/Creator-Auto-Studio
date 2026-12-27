# API integrations — V1.2

## Phạm vi và trạng thái / Scope

| Integration | Implementation | Required credential and action |
|---|---|---|
| OpenAI text | Chat Completions JSON mode | Own API key, compatible model (default gpt-6-luna), user confirms prompt |
| Gemini text | generateContent REST | Gemini API key, default gemini-3.8-flash |
| Anthropic text | Messages REST | Claude API key, default claude-haiku-5-5 |
| TTS | Gemini Interactions speech generation | Gemini API key, default gemini-3.8-flash-tts, preset voice, generated WAV |
| ASR | OpenAI audio transcription | OpenAI API key, default gpt-transcribe, selected audio ≤25 MB |
| YouTube | Desktop OAuth PKCE/state + refresh, resumable upload | User's Desktop client JSON or valid OAuth token; private video only, audience choice |
| Facebook | Graph API v27.0 Page Reel start, upload, finish and status | Authorized Page token, deliberate PUBLIC post confirmation |
| TikTok | Content Posting draft upload and status | Approved app access token, video.upload and user.info.basic, user finishes in inbox |

Real HTTPS requests are implemented. They require an authorized account, provider access, quota, potentially billing, and network. CI mocks the provider responses and never uses real tokens, calls billed AI, posts publicly or claims provider approval.

## Thiết lập BYOK

1. Tạo project/tài khoản API ở trang chính thức: [OpenAI API Keys](https://platform.openai.com/api-keys), [Google AI Studio](https://aistudio.google.com/apikey), [Anthropic Console](https://console.anthropic.com/).
2. Xem giá/giới hạn và đặt ngân sách/cảnh báo ở nhà cung cấp. Gói ChatGPT/Claude không mặc nhiên cho quyền API. Cài đặt → chọn provider → nhập key → lưu. Kiểm tra có credential, không đồng nghĩa key còn hợp lệ.
3. Studio → chọn provider/model hiện có trong project. Preview prompt rồi đồng ý gửi. App yêu cầu JSON script/caption/hashtags, kiểm tra độ dài trước khi lưu; timeout/permission/quota/malformed output không tạo bản nháp giả.
4. TTS: soạn lời đọc tối đa 4.000 ký tự, chọn giọng Gemini, đồng ý sinh giọng, tệp WAV được lưu vào assets và tự chọn để render. Ghi rõ đây là giọng AI; kiểm tra thời lượng và quyền sử dụng. ASR: chọn file audio local hỗ trợ rồi bấm chép lời. Kết quả vào trường script, cần xem/sửa và lưu; chưa phải forced alignment.

## OAuth YouTube (không cần backend public)

- Trong [Google Cloud Console](https://console.cloud.google.com/), tạo project, bật YouTube Data API v3, cấu hình consent screen và test user/verification nếu yêu cầu.
- Tạo OAuth client loại **Desktop app**, tải JSON về máy. Không commit/chia sẻ JSON. Ứng dụng không sử dụng client secret có sẵn của tác giả.
- Cài đặt → Connect Google account → chọn JSON. Trình duyệt Google mở, xác minh project, account và quyền rồi cấp phép. Listener 127.0.0.1 trên cổng ngẫu nhiên chỉ hoạt động tối đa khoảng 3 phút, PKCE S256 + state; scope youtube.upload và youtube.readonly để kiểm tra kênh/trạng thái. Token và OAuth client được lưu DPAPI; refresh bằng token endpoint chính thức. Thu hồi quyền từ Google Account nếu không dùng.
- Đặt API mode cho YouTube, tạo lịch, tới Ready chọn Review & send, xác minh account ID/title, xác định video dành cho trẻ em hay không. Upload private kèm title/caption; app không tự đổi public. Mở Studio để chỉnh privacy, kiểm tra processing, thông tin nội dung tài trợ, nội dung tổng hợp, quyền và yêu cầu khác.
- Một token được cấp riêng có thể nhập vào mục YouTube BYOK, với cả scope upload/read. Nếu hết hạn hãy cấp lại.

## Facebook (Page Reels)

- Tạo [Meta developer app](https://developers.facebook.com/), cấu hình quyền/quy trình App Review nếu cần. Chỉ dùng Page access token của chính Page được ủy quyền, có quyền tạo nội dung và đọc trạng thái (ví dụ pages_manage_posts/pages_read_engagement, tùy cấu hình).
- Dùng công cụ Graph API Explorer hoặc quy trình OAuth chính thức của app đã được duyệt để lấy **Page** token phù hợp; không dùng token cá nhân, cookie hoặc mật khẩu. Đăng nhập/refresh Meta OAuth bên ngoài ứng dụng này; thay token khi hết hạn.
- Nhập token Facebook ở Cài đặt, channel mode API, tạo lịch. Khi Ready, ứng dụng lấy Page ID/tên/category để kiểm tra đúng tài khoản đích. Bấm xác nhận chỉ khi muốn **đăng công khai**. Không dùng để thử nghiệm tùy tiện trên Page thật.
- App dùng Graph v27.0 /me/video_reels (start, binary transfer, finish) và đọc /video-id?fields=status. Chỉ đánh dấu Posted khi API báo publishing complete và video ready. Meta có thể thay đổi giới hạn/tính năng; lỗi 401/403/429 phải dừng kiểm tra chính sách.

## TikTok (bản nháp, không Direct Post)

- Đăng ký app ở [TikTok for Developers](https://developers.tiktok.com/), thêm Content Posting API và yêu cầu quyền video.upload, user.info.basic; trải qua app review/sandbox theo điều kiện nền tảng. Thực hiện OAuth theo flow được TikTok phê duyệt bên ngoài phần mềm này, nhập access token chính thức còn hạn vào vault.
- Chọn mode API, tạo lịch rồi bấm gửi, xác minh đúng creator. App init file upload, gửi file lên upload URL TikTok và lưu publish_id. Giới hạn 64 MB để dùng một chunk.
- Check API status: SEND_TO_USER_INBOX chỉ là draft -> mở thông báo inbox TikTok, hoàn thiện caption, privacy, AI/brand disclosure và tự bấm post theo quy định. PUBLISH_COMPLETE mới đánh dấu đã đăng. Không có Direct Post tự động.

## API safety & failure recovery

- All external generation/upload/status/download actions require explicit consent. Scheduler only advances ready/missed; no unattended public publishing. Use manual Quick Kit if no credential or platform approval. A single external operation lock prevents concurrent billed requests and duplicate uploads. The account is verified again before claiming a ready schedule.
- No cookies, password collection, proxy rotation, scraping, mass-account automation, fake engagement, custom outbound endpoint or automatic retry of writes. All provider endpoints are fixed HTTPS; redirects are disabled and returned upload URLs must be on the corresponding exact provider host. A provider reference is stored before transfer where available. Never log raw response, secrets or signed URLs.
- On timeout, interruption or uncertain provider result, the row becomes unknown; it cannot be uploaded again. Check status only for a saved ID and the same account, otherwise reconcile in official dashboards. Do not create a replacement job without checking for duplicates.
- A provider-reported failure is distinct from a user-confirmed manual post. YouTube private upload remains uploaded, not publicly posted. Status checks are user-triggered; no background network polling.
- For credentials: delete local vault entry (not provider revocation), revoke in official account, rotate if leaked. No secret GET endpoint.

## API contract (localhost only)

Existing V1.1 API is preserved. Mutating requests require JSON, `X-App-Token` from GET /api/bootstrap, same origin.

| Endpoint | Purpose |
|---|---|
| POST /api/jobs | idea, skills, optional provider ("mock" default), model, consent=true for API |
| POST /api/voice | text, model, voice, consent; returns generated local asset filename |
| POST /api/transcribe | file (asset basename), model, consent; returns text |
| POST /api/oauth/youtube | client (Desktop Google credential JSON), consent; vault presence only |
| POST /api/account/<platform> | consent; verifies authorized destination ID/name |
| POST /api/schedule/<id>/upload | consent, account_id, made_for_kids (boolean for YouTube); claims ready API row |
| POST /api/schedule/<id>/status | consent; checks remote ID with same account |
| GET/POST /api/ffmpeg | availability, source and installation state; POST consent to install pinned Windows FFmpeg in source mode only; EXE uses built-in FFmpeg |

## Official references (verified December 2026)

- [OpenAI JSON mode](https://developers.openai.com/api/docs/guides/structured-outputs), [model catalog](https://developers.openai.com/api/docs/models), [ASR](https://developers.openai.com/api/docs/guides/speech-to-text).
- [Gemini REST](https://ai.google.dev/api/generate-content), [speech generation](https://ai.google.dev/gemini-api/docs/speech-generation).
- [Claude API versions](https://platform.claude.com/docs/en/api/versioning), [API keys](https://platform.claude.com/docs/en/manage-claude/api-keys), [model catalog](https://platform.claude.com/docs/en/models/overview).
- [Google desktop OAuth](https://developers.google.com/identity/protocols/oauth2/native-app), [YouTube videos.insert](https://developers.google.com/youtube/data/reference/rest/v3/videos/insert), [resumable upload](https://developers.google.com/youtube/data/guides/using_resumable_upload_protocol).
- [Meta official upload collection](https://www.postman.com/meta/facebook/http-request/23987686-d2ee92bf-976b-4208-b02f-acc51674b07e), [finish](https://www.postman.com/meta/facebook/http-request/23987686-0b79260c-96bd-49de-875b-6076213785fc).
- [TikTok draft upload](https://developers.tiktok.com/docs/en/content-posting-api-reference-upload-video), [status](https://developers.tiktok.com/docs/en/content-posting-api-reference-get-video-status), [transfer](https://developers.tiktok.com/docs/en/content-posting-api-media-transfer-guide).
- [FFmpeg downloads](https://ffmpeg.org/download.html), [Gyan FFmpeg 8.1.2 SHA-256 manifest](https://github.com/microsoft/winget-pkgs/blob/master/manifests/g/Gyan/FFmpeg/8.1.2/Gyan.FFmpeg.installer.yaml), [PyInstaller data paths](https://pyinstaller.org/en/stable/runtime-information.html).

## Live acceptance checklist (user-owned sandbox; not CI)

- [ ] Enable and confirm provider billing limits. Generate one harmless draft per enabled text provider; verify real invoice/usage.
- [ ] Generate one short original narration and transcribe your own short recording.
- [ ] Test OAuth consent/deny/expire/revoke with your own approved YouTube project; confirm destination; upload private test video.
- [ ] Test Facebook in a permitted test Page only, validate permissions and processing. Never publish on a production Page without permission.
- [ ] Test TikTok approved test creator, check draft inbox and complete manually only if intended.
- [ ] Test interrupted network, revoked/expired token and duplicate action. Reconcile official dashboard.
- [ ] On a clean Windows x64 PC, verify signed hash, EXE launch, bundled FFmpeg without installation, offline render and data persistence. No live accounts are provisioned by this repository.

