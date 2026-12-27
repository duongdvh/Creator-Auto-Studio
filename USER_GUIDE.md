# USER_GUIDE — Creator Auto Studio V1.1

> Hướng dẫn Windows dành cho người mới và nhóm 1–3 người. Phần mềm mã nguồn mở MIT, chạy local, không yêu cầu máy chủ trả phí. Bản skeleton không gọi AI thật và không tự đăng mạng xã hội (MXH).

## 1. Môi trường và những gì cần chuẩn bị

### 1.1. Cấu hình

| Thành phần | Khuyến nghị |
|---|---|
| Hệ điều hành | Windows 10/11 64-bit hoặc Windows Server có môi trường desktop còn được hỗ trợ, cập nhật bảo mật đầy đủ |
| Python | Python 3.11 trở lên; khuyến nghị bản 3.12 hoặc 3.13 ổn định, có pip và venv |
| FFmpeg | Một build Windows có `libx264`, AAC, bộ lọc `subtitles` (libass), `lavfi`; có thể kèm ffprobe |
| Trình duyệt | Microsoft Edge, Chrome hoặc Firefox hiện đại |
| Máy | Gợi ý 4 GB RAM nếu chỉ dùng dashboard; 8 GB RAM, CPU 4 lõi và SSD nếu render video thường xuyên. Không bắt buộc GPU |
| Ổ đĩa | Chừa tối thiểu vài GB cho asset, video, tệp ZIP; dung lượng thực tế phụ thuộc số video |
| Internet | Lần đầu cài Python/phụ thuộc, tải FFmpeg; khi tự vào trang MXH. Mock, SQLite, DPAPI và render không cần AI API |
| Tài khoản MXH | Người sở hữu/quản lý được ủy quyền; bật MFA. Không nhập mật khẩu/cookie vào app |

**Chi phí:** phần mềm không thu phí; máy/VPS, Internet, phần mềm bên thứ ba, API tính phí (nếu tích hợp sau) do bạn chi trả. Sử dụng mock và FFmpeg không gọi dịch vụ AI. Không có cam kết kiếm tiền, được duyệt kiếm tiền hoặc không bị hạn chế bởi nền tảng.

### 1.2. Thành phần app

- Python Flask + Waitress phục vụ UI nội bộ tại `http://127.0.0.1:8765`; không yêu cầu Node.js, Docker, MySQL hoặc cloud database.
- SQLite lưu job, cài đặt, lịch và log trên máy.
- Windows DPAPI mã hóa khóa theo tài khoản Windows hiện tại.
- FFmpeg thực hiện ghép asset, lời đọc, nhạc do bạn cung cấp, phụ đề, intro/outro và viền.
- Giao diện Việt/Anh. File nhãn: `i18n/vi.json`, `i18n/en.json`.
- **AI và adapter đăng MXH là mock/stub.** Đây không phải sản phẩm đã được nền tảng duyệt API.

## 2. Cài đặt và chạy lần đầu

### Bước 1 — Giải nén dự án

Giải nén ZIP vào một thư mục cá nhân có quyền ghi, ví dụ `C:\Users\YourName\Documents\CreatorAutoStudio`. Đừng chạy từ bên trong ZIP. Không dùng thư mục đồng bộ công cộng hoặc thư mục dùng chung không kiểm soát quyền.

Thư mục chứa trực tiếp `start.bat`, `README.md`, `requirements.txt`, `LICENSE`, `backend`, `frontend`, `i18n`, `skills`, `tests`.

### Bước 2 — Cài Python

1. Mở [Python for Windows](https://www.python.org/downloads/windows/).
2. Chọn bản Python ổn định 64-bit phù hợp máy. Bật tùy chọn thêm Python vào PATH nếu trình cài đặt có tùy chọn đó; cài pip và môi trường ảo.
3. Đóng và mở lại PowerShell. Kiểm tra:

```powershell
py --version
python --version
python -m pip --version
```

Một trong hai lệnh `py` hoặc `python` phải chạy được. Nếu bạn chỉ có `py`, dùng `py -3 -m pip --version`.

### Bước 3 — Cài FFmpeg

1. Vào [FFmpeg Downloads](https://ffmpeg.org/download.html), phần Windows EXE Files, chọn một bản build được liên kết chính thức.
2. Giải nén và tìm thư mục `bin` chứa `ffmpeg.exe` (ví dụ `C:\Tools\ffmpeg\bin`).
3. Mở Start → tìm **Edit environment variables for your account** → User variables → Path → Edit → New → thêm đường dẫn bin của FFmpeg. Không thay thế hay xóa các mục Path khác.
4. Mở lại terminal và chạy:

```powershell
ffmpeg -version
ffmpeg -filters | findstr /I "subtitles"
ffmpeg -encoders | findstr /I "libx264"
ffprobe -version
```

Nếu không có bộ lọc subtitles hoặc libx264 thì đổi build FFmpeg. ffprobe chỉ hữu ích khi chẩn đoán. Dashboard vẫn mở khi FFmpeg chưa có, nhưng không render được.

### Bước 4 — Khởi động

1. Nhấp đúp `start.bat`. Lần đầu nó tạo `.venv` riêng rồi cài Flask/Waitress từ `requirements.txt`. Nếu máy không có mạng, hãy cài phụ thuộc từ nguồn đã duyệt hoặc wheel nội bộ trước.
2. Chờ trình duyệt tự mở trang [Creator Auto Studio](http://127.0.0.1:8765). Nếu không mở, dán URL vào trình duyệt.
3. Trong Tổng quan kiểm tra FFmpeg và DPAPI. Không nhập khóa thật trước khi chạy bộ kiểm thử.
4. Giữ cửa sổ console đang chạy. Để dừng server, nhấn Ctrl+C trong cửa sổ đó. Chờ render xong trước khi dừng. Đóng riêng tab trình duyệt không dừng server.

**Cách chạy bằng tay nếu start.bat không chạy:** mở PowerShell trong thư mục gốc, chạy:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m backend.app
```

Nếu không có `py`, thay lệnh đầu bằng `python -m venv .venv`. Không cần quyền Administrator, không cần thay ExecutionPolicy. Mặc định chỉ chạy một instance trên port 8765.

### Bước 5 — Chạy bộ test trước khi dùng dữ liệu thật

Chạy `test.bat` sau khi cài phụ thuộc hoặc chạy trực tiếp:

```powershell
.\.venv\Scripts\python.exe -m compileall -q backend tests
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Các test dùng thư mục tạm, credential giả và dữ liệu giả. Test render cần FFmpeg; test DPAPI cần Windows. Dòng `skipped` nghĩa là chưa kiểm thử tính năng tương ứng, không phải đã pass.

### Dữ liệu được lưu ở đâu?

Mở Cài đặt để xem đường dẫn thực tế. Mặc định:

```text
%LOCALAPPDATA%\CreatorAutoStudio\
  studio.sqlite3   Job, prompt, script, lịch, metadata, nhật ký (không mã hóa)
  vault\           *.dpapi — khóa được mã hóa bằng DPAPI theo tài khoản Windows
  assets\          Bản sao ảnh, clip, voice, nhạc và font của bạn
  renders\         Mỗi job có video.mp4, file phụ đề, script, caption và ZIP
  skills\          Bản skill đang dùng; tách khỏi code mẫu trong thư mục dự án
```

- **Không đưa bất kỳ dữ liệu runtime nào lên GitHub.** Giữ riêng `studio.sqlite3`, `vault`, asset cá nhân, video và khóa. Không đưa key vào skill, prompt, file .md, screenshot, log hay file .env. `.gitignore` giúp tránh vô tình commit nhưng không phải cơ chế bảo mật.
- Để chia sẻ cấu hình, chỉ dùng chức năng xuất preset hoặc skill sau khi kiểm tra nội dung. Không chia sẻ thư mục vault/database.
- Dừng app rồi sao lưu file SQLite, skills và asset qua nơi lưu trữ riêng, có mã hóa. Đừng sao lưu key sang máy người khác; nhập lại khóa mới trên máy mới. DPAPI thường gắn với máy và tài khoản Windows hiện tại. Bảo vệ toàn bộ thư mục bằng quyền Windows và BitLocker (nếu có). Prompt, script, video và dữ liệu channel không tự mã hóa.
- Mã nguồn mới không ghi đè bản skill đã chỉnh trong `%LOCALAPPDATA%`. Khi đổi máy, import các file JSON skill/preset đã kiểm tra. Liên hệ nhà cung cấp để thu hồi key nếu nghi lộ.

## 3. BYOK — Lưu khóa an toàn và kiểm soát phí

### 3.1. BYOK là gì?

BYOK = Bring Your Own Key. Bạn tự tạo tài khoản API và tự chịu phí theo giá/giới hạn của nhà cung cấp. Bản V1.1 không gửi dữ liệu ra AI, kể cả khi có khóa đã lưu. Nút **Tạo bản nháp (mock)** sinh ví dụ cục bộ để bạn tập sử dụng.

### 3.2. Tạo credential khi phát triển tích hợp thật

Dùng cổng chính thức của nhà cung cấp, không mua key rẻ không rõ nguồn, không dùng key đi mượn. Tạo project riêng, quyền tối thiểu, thiết lập ngân sách/cảnh báo và giới hạn nếu nhà cung cấp hỗ trợ. Kiểm tra hóa đơn định kỳ. API có thể tính phí khác với gói chat trả phí.

| Nhà cung cấp | Trang chính thức để bắt đầu |
|---|---|
| OpenAI | [API Keys](https://platform.openai.com/api-keys) |
| Google Gemini | [Google AI Studio](https://aistudio.google.com/) |
| Anthropic | [Anthropic Console](https://console.anthropic.com/) |
| YouTube | [Google for Developers](https://developers.google.com/youtube) |
| Facebook | [Meta for Developers](https://developers.facebook.com/) |
| TikTok | [TikTok for Developers](https://developers.tiktok.com/) |

Đối với MXH, dùng OAuth/ủy quyền chính thức có scope phù hợp, không lưu mật khẩu, session cookie, mã 2FA hay thông tin đăng nhập thu thập bằng trình duyệt. Bản này chưa thực hiện OAuth, refresh token, consent, kiểm tra quyền hoặc API upload. Bạn không cần key MXH để dùng quick-post kit.

### 3.3. Lưu hoặc xóa khóa trong app

1. Cài đặt → Kho khóa BYOK → chọn nhà cung cấp. Khi kiểm thử chọn OpenAI và nhập một chuỗi giả, không dùng khóa sản xuất.
2. Nhấn **Lưu khóa mã hóa**. Trạng thái hiển thị Đã lưu (chưa kiểm tra). Không có nút xem lại secret và app xóa ô nhập sau khi gửi.
3. Kiểm tra thư mục vault chỉ có file `.dpapi`. Không gửi các file này cho người khác.
4. Nhấn **Xóa khóa** để xóa file local, và thu hồi khóa thật tại cổng nhà cung cấp nếu không còn sử dụng.
5. Nếu đổi Windows account hoặc máy, tạo/nhập lại key dưới tài khoản mới. DPAPI lỗi thì app trả lỗi, không ghi key dạng plaintext.

**Giới hạn bảo mật:** app chỉ dành cho một người điều khiển đáng tin trên một hệ thống. DPAPI bảo vệ dữ liệu lưu trữ, không chống được mã độc đang chạy bằng chính tài khoản Windows đó. Không mở port 8765 ra mạng hoặc chia sẻ quyền truy cập localhost. API không đăng nhập nhiều người; cơ chế token local ngăn yêu cầu ngoài origin thông thường nhưng không phải xác thực người dùng qua mạng.

## 4. AI Skills và Studio tạo video

### 4.1. Dùng 2 skill mẫu

- **Hoạt hình kể chuyện** (`hoat-hinh-ke-chuyen`): tạo cấu trúc truyện, tình huống và kết, dùng nhân vật/asset nguyên bản.
- **Giới thiệu công cụ** (`gioi-thieu-cong-cu`): nêu vấn đề, thử thao tác thực tế, giới hạn và công khai tài trợ nếu có.

Skill dạng dữ liệu; mỗi thư mục có `SKILL.md` và `meta.json`. Không chạy mã, script hay lệnh chứa trong Markdown. Tuy nhiên nội dung skill được dùng làm prompt; khi tích hợp AI thật, phải kiểm tra skill từ bên thứ ba và không cho model truy cập secret hoặc tự thực hiện hành động.

### 4.2. Tạo, sửa, nhân bản, thử và chia sẻ skill

1. Mở **AI Skills**. Chọn một skill để xem nội dung Markdown.
2. Nhấn **Tạo skill**; nhập ID 2–48 ký tự, chữ thường/số/dấu gạch nối, bắt đầu bằng chữ/số; tên, mô tả và Markdown. Bật checkbox, nhấn Lưu.
3. Sửa skill: chọn skill, thay nội dung, nhấn Lưu. ID cũ không đổi. Bỏ tick và lưu để tắt. Skill tắt không chọn được trong job mới.
4. Nhân bản: chọn skill → Nhân bản → đổi ID mới → Lưu.
5. Nhập ý tưởng ở phần Thử skill, nhấn Xem trước Prompt. Cần lưu skill đang bật trước.
6. Xuất JSON để gửi bạn bè. Kiểm tra không có API key hoặc thông tin riêng trong Markdown/metadata.
7. Người nhận dùng Nhập JSON. Nếu ID đã tồn tại, đổi ID trong bản JSON hoặc nhân bản thủ công; app không ghi đè tự động.

Ví dụ file skill chia sẻ (không chứa khóa):

```json
{
  "id": "demo-cong-cu",
  "title": "Demo công cụ học tập",
  "description": "Video thử nghiệm ngắn",
  "enabled": true,
  "markdown": "# Yêu cầu\nMở đầu bằng một vấn đề, demo có kiểm chứng, không hứa hẹn kết quả."
}
```

### 4.3. Làm video đầu tiên

1. Studio tạo video → nhập ý tưởng: “Một chú mèo học cách lên lịch học” hoặc link/tên công cụ do bạn tự kiểm chứng. App không tự truy cập website trong link.
2. Chọn 1–2 skill đang bật. Nhấn **Xem trước Prompt**; đọc toàn bộ và chỉnh ý tưởng/skill nếu cần. Số token ước lượng theo byte/4, không phải bộ tokenizer của nhà cung cấp và có thể sai nhiều với tiếng Việt.
3. Nhấn **Tạo bản nháp (mock)**. Script, caption, hashtag mẫu xuất hiện. App lưu ID và nội dung snapshot skill đã dùng; sửa skill sau này không đổi lịch sử video.
4. Biên tập kịch bản và caption cho phù hợp, kiểm chứng phát biểu, tránh nội dung sao chép. Tự ghi âm lời đọc (ví dụ WAV) bằng công cụ riêng nếu muốn có giọng.
5. Cài đặt → sao chép đường dẫn thư mục assets vào File Explorer. Chép asset hợp pháp, dùng file ngắn và tên dễ đọc; mỗi file giới hạn 500 MB:
   - hình: PNG/JPG/JPEG/WebP; video: MP4/MOV/MKV;
   - voice, nhạc nền: WAV/MP3/M4A/AAC/FLAC/OGG;
   - font: TTF/OTF, tên family phải đúng (mặc định Arial).
6. Quay lại Studio → Làm mới asset. Chọn hình/clip chính, voice, nhạc tùy chọn. Có thể bỏ trống hình (nền màu) và audio (track im lặng).
7. Chọn 5–120 giây cho phần chính; intro/outro nếu chọn sẽ thêm 2 giây mỗi phần, không lấy audio gốc của clip. Có tùy chọn viền. Render mặc định MP4 H.264/AAC dọc 720×1280, 30 fps.
8. Bấm Render FFmpeg. Chờ tới trạng thái Đã render (chỉ một render cùng lúc; tối đa 10 phút). Trình duyệt kiểm tra trạng thái mỗi 5 giây. Nếu lỗi, xem Nhật ký.
9. Preview video; xem lại âm lượng, dấu tiếng Việt, phụ đề. Bản skeleton tạo timing phụ đề từ kịch bản theo độ dài, **không đồng bộ lời nói tự động**; đoạn quá dài có thể chỉ hiện phần đầu, nên viết script ngắn hoặc tăng duration.
10. Tải **Gói đăng nhanh**: ZIP có video.mp4, captions.srt, script.txt, caption.txt, hashtags.txt, UPLOAD_LINKS.txt, README.txt. Kiểm tra đủ quyền với mọi asset trước khi chia sẻ/đăng.

Không có AI tạo hoạt hình, ảnh, TTS, ASR hoặc video generative thật trong skeleton. Phần render sử dụng asset do bạn chọn; muốn tích hợp thêm AI, xem `backend/providers.py` và `API_INTEGRATION.md`.


## 5. Quy trình hằng ngày — lịch 07:00 & Hybrid

### 5.1. Chuẩn bị từ tối hôm trước

| Thời điểm minh họa | Công việc |
|---|---|
| 20:00 | Chọn chủ đề, skill, viết và kiểm tra nội dung |
| 20:30 | Render, xem lại MP4, caption, hashtag, quyền sử dụng |
| 21:00 | Thiết lập một lô cho ngày hôm sau, chọn YouTube/Facebook/TikTok và giờ chung 07:00 |
| 07:00–07:15 ngày hôm sau | Mở app và chuẩn bị từng bài theo giờ được phân bổ |
| Sau đăng | Xác minh trong trang quản trị nền tảng rồi xác nhận thủ công trong app |

1. Cài đặt → Giờ mặc định 07:00, jitter tối đa 15 phút. Có thể giảm về 0, chẳng hạn khi cần một giờ chính xác. Jitter là **điều phối khối lượng công việc**, không giúp vượt giới hạn hay đánh lừa hệ thống chống spam.
2. Đặt tên gợi nhớ kênh YouTube/Facebook/TikTok (không phải kết nối tài khoản thật). Bản mặc định chọn Gói đăng nhanh. Nếu chọn API, app chỉ hiển thị API stub và chuyển sang Quick Kit khi đến giờ.
3. Lịch đăng → chọn video Đã render chưa có lô → chọn ngày và giờ 07:00 theo **giờ máy chủ Windows** → chọn các nền tảng → Tạo lịch.
4. Mỗi nền tảng được cộng một số phút ngẫu nhiên 0–15 (hoặc theo mức bạn chọn), lưu cố định vào SQLite. Ví dụ 07:02, 07:07 và 07:14; kết quả thực tế khác nhau. Nếu phạm vi đủ rộng app dùng phút khác nhau; mức thấp có thể trùng. Không random lại khi restart.
5. Khi tới giờ, app chuyển pending thành ready và hiển thị Gói đăng nhanh + link trang tải lên chính thức. Nếu bật **Tự mở trang tải lên** trong Cài đặt, server thử mở tab browser trên chính máy Windows đó; không tự gõ, tự click, đăng nhập hay submit. Nếu tab không mở được, dùng link trong Lịch đăng. Tùy nền tảng/link còn thay đổi hoặc yêu cầu login.
6. Mở ZIP, xem đúng nền tảng/tài khoản, tự upload video, điền caption và hashtag phù hợp, thiết lập quyền riêng tư, khai báo quảng cáo/AI nếu cần, kiểm tra preview theo yêu cầu nền tảng.
7. Sau khi đăng thành công và kiểm tra bài trên trang chính thức, nhấn **Xác nhận đã đăng** → chấp thuận. App ghi nhận tự xác nhận, không có ID bài đăng hoặc kiểm tra API thật.

### 5.2. Trạng thái lịch và xử lý lỗi

| Trạng thái | Ý nghĩa | Phải làm gì |
|---|---|---|
| pending | Lịch đã lưu, chưa tới giờ | Giữ server chạy; kiểm tra giờ/ngày |
| ready | Gói đăng nhanh tới giờ | Tự tải lên; nếu chọn API, stub chuyển sang gói nhanh |
| missed | Server gián đoạn, quá giờ khi khởi động lại, hoặc thiếu file | Kiểm tra lại video và chọn giờ tương lai mới để Chuyển lại lịch |
| posted | Người dùng tự xác nhận đã đăng | Kiểm tra bài ngoài nền tảng; không phải xác minh tự động |
| cancelled | Hủy lịch | Không tự tiếp tục; nếu cần, tạo video job mới |

Khi server khởi động lại, mọi pending đã quá giờ → missed; pending tương lai vẫn giữ. Trong phiên chạy, nếu wake/sleep làm trễ hơn 120 giây, job được chuyển missed. **Không tự dồn nhiều bài đăng bù ngay khi server trở lại.** Bạn phải kiểm tra trạng thái bài bên ngoài nền tảng trước khi lên lịch lại.

Để lên lịch lại: khôi phục đủ file render nếu bị thiếu, đặt một ngày giờ tương lai ở form trên, bấm Chuyển lại lịch đúng mục missed. Mục pending mới có jitter = 0 cho lần chạy bù đã chọn thủ công. Nếu render file bị mất, phục hồi từ backup; nếu không còn bản đúng, tạo job mới và hủy lịch cũ. Mỗi job chỉ có một lô, một mục trên mỗi nền tảng; ngay cả lịch đã hủy thì tạo job mới để tránh bài trùng. Job đã lên lịch được khóa không sửa nội dung.

### 5.3. Chia việc nhóm 1–3 người

- Người 1: nghiên cứu ý tưởng, kiểm chứng nội dung và biên tập skill.
- Người 2: tạo asset/voice, kiểm tra chất lượng video và quyền tài sản.
- Người 3: điều phối lịch, tự tải lên nền tảng và xác minh. Nếu nhóm chỉ 1–2 người, có thể kiêm nhiệm.
- Sử dụng **mỗi người một máy/app và Windows account riêng**, hoặc một người chịu trách nhiệm thao tác máy trung tâm qua RDP riêng. Chỉ trao đổi skill/preset và asset/gói đăng đã được duyệt, qua nơi chia sẻ riêng.
- Không dùng app chung qua LAN/Internet hoặc cùng lúc chạy nhiều app trên một port. Skeleton không có đăng nhập, tenant, phân quyền, khóa đồng bộ giữa các thiết bị hoặc đồng bộ database. Dùng bảng phân công nội bộ để tránh đăng cùng một video hai lần.

## 6. VPS Windows an toàn

### 6.1. Chuẩn bị và kết nối

1. Dùng VPS Windows còn được hỗ trợ, thiết lập Windows Update, firewall, Defender/bảo mật phù hợp. Chọn user riêng không phải Administrator cho app; mật khẩu mạnh, MFA/VPN/gateway do nhà cung cấp hỗ trợ. Không lưu khóa thật nếu chưa kiểm chứng môi trường VPS.
2. **Không mở inbound port 8765; không đổi bind sang 0.0.0.0, :: hoặc IP công cộng.** Không cấu hình NAT port forwarding hoặc reverse proxy công khai dashboard. App không có auth người dùng và chạy HTTP loopback.
3. Truy cập bằng RDP qua private VPN/RD Gateway/giải pháp có kiểm soát truy cập. Không phơi RDP trực tiếp trên Internet. Nếu dùng Tailscale, chỉ cho người/thiết bị được cấp phép truy cập RDP qua tailnet; không bind dashboard vào IP Tailscale hay bật Funnel/public sharing.
4. Sau khi vào Windows VPS qua RDP, cài Python/FFmpeg và chạy `start.bat` bằng đúng user đó. Mở browser trên VPS tại URL localhost. DPAPI và dữ liệu thuộc Windows account của VPS.
5. Kiểm tra bind trên **VPS**:

```powershell
Get-NetTCPConnection -LocalPort 8765 -State Listen |
  Select-Object LocalAddress, LocalPort, OwningProcess
```

Kỳ vọng LocalAddress = 127.0.0.1, không phải 0.0.0.0. Đừng thêm firewall rule cho app. Từ máy khác, IP VPS:8765 không được truy cập trực tiếp.

### 6.2. Tùy chọn SSH Tunnel

Chỉ áp dụng nếu VPS đã có OpenSSH Server cấu hình riêng, khóa SSH an toàn, kiểm tra host key, cho phép forwarding riêng tư. Trên máy bạn:

```powershell
ssh -N -L 127.0.0.1:8765:127.0.0.1:8765 USER@PRIVATE_VPS_HOST
```

Thay USER và PRIVATE_VPS_HOST bằng thông tin của bạn. Giữ đúng port 8765 và truy cập `http://127.0.0.1:8765` trên máy mình. Nếu port local đang được app khác sử dụng hãy dừng phiên app local của chính bạn trước; không dừng dịch vụ hệ thống. Không bật `-g` hoặc RemoteForward; không bỏ xác minh host key.

### 6.3. Chạy 24/7, tự chạy lại sau reboot

- Đặt múi giờ Windows đúng với lịch mong muốn (ví dụ UTC+07:00 tại Việt Nam). Chỉ đổi giờ khi không có lịch pending; nếu đổi múi giờ, kiểm tra lại toàn bộ thời gian hiển thị. Chọn giờ theo server, không theo máy client.
- Không để VPS sleep. Không log off nếu app cần phiên tương tác. RDP Disconnect khác log off, nhưng chính sách nhà cung cấp có thể dừng session; kiểm chứng trước.
- Có thể dùng Task Scheduler với Trigger **At log on** của user ứng dụng (không cần Administrator) và Action Start a program: `cmd.exe`, arguments: `/c "C:\path\CreatorAutoStudio\start.bat"`, Start in thư mục dự án. Thay path thực tế. Chọn chạy dưới đúng user, không chạy elevated. Chọn không khởi tạo instance mới nếu đang chạy.
- Test bằng reboot máy thử: đăng nhập lại, kiểm tra dashboard mở, pending tương lai giữ nguyên, pending quá hạn chuyển missed. Không giả định sẽ tự đăng thành công nếu tắt VPS.
- Với nhu cầu chạy khi không đăng nhập, cần phát triển launcher/service riêng, user profile DPAPI và cơ chế giám sát process; V1.1 chỉ có launcher tương tác. Không tự mở browser được khi chạy không có desktop. 
- Định kỳ sao lưu dữ liệu riêng, kiểm tra dung lượng đĩa, update dependency có kiểm thử, không sao chép SQLite đang mở; dừng app trước backup. Chỉ export preset/skill cho đồng đội.

Tham khảo bảo mật: [Microsoft — DPAPI](https://learn.microsoft.com/en-us/windows/win32/api/dpapi/nf-dpapi-cryptprotectdata), [Microsoft — bảo vệ truy cập Remote Desktop](https://learn.microsoft.com/en-us/security/privileged-access-workstations/privileged-access-intermediaries).

## 7. Troubleshooting, chính sách MXH và Checklist thử nghiệm

### 7.1. Lỗi thường gặp

| Hiện tượng | Nguyên nhân có thể | Khắc phục |
|---|---|---|
| Python is not recognized | Chưa cài hoặc PATH chưa cập nhật | Cài Python từ python.org, mở lại terminal, kiểm tra py/python |
| pip/venv lỗi | Thiếu mạng/quyền ghi, môi trường hỏng | Giải nén vào thư mục cá nhân; chạy pip trong .venv; nếu cần đổi tên .venv cũ và tạo lại. Không tắt bảo mật máy |
| Port 8765 bị chiếm | App đã chạy hoặc ứng dụng khác đang nghe | Kiểm tra PID bằng Get-NetTCPConnection; nếu là Creator Auto Studio của bạn thì dùng phiên đang chạy hoặc Ctrl+C. Không tùy tiện kill process |
| Invalid Host / Origin | Mở bằng IP VPS, hostname khác hoặc port tunnel khác | Dùng đúng http://127.0.0.1:8765; RDP/SSH Tunnel theo mục 6 |
| Invalid local request token | App restart, tab còn token cũ | Tải lại trang. Không gửi token cho người khác |
| FFmpeg not found | FFmpeg chưa có PATH | Cài & thêm bin vào PATH; đóng rồi mở lại start.bat |
| render_failed: ffmpeg_failed | Build thiếu libass/libx264, file lỗi, font sai | Render 5 giây, không asset rồi thêm từng file; kiểm tra FFmpeg filters, encoder. Hãy thử file MP4/PNG/WAV thông dụng |
| render_failed: ffmpeg_timeout | Render >10 phút | Giảm duration, dùng ảnh nhỏ/clip đã nén, kiểm tra CPU, ổ đĩa |
| Video không có tiếng | Chưa chọn voice/music hoặc file lỗi | Chọn file WAV/MP3 hợp lệ, preview; clip nguồn không lấy audio tự động |
| Sub tiếng Việt lỗi hoặc lệch voice | Font không hỗ trợ; timing mock | Chọn Arial/font có tiếng Việt, kiểm tra tên family; rút ngắn câu hoặc sửa timing bằng công cụ ngoài |
| Key lưu lỗi | Không phải Windows hoặc DPAPI profile lỗi | Dùng đúng Windows user; không vô hiệu hóa mã hóa; tạo key mới nếu chuyển máy |
| Lịch không chuyển ready | Server tắt, giờ/múi giờ sai, chưa tới giờ | Giữ server chạy; xem giờ máy chủ; refresh; nếu missed thì requeue sau khi kiểm tra |
| Link MXH không mở/đòi login | Browser khác, không có phiên hoặc nền tảng đổi đường dẫn | Mở trang chính thức bằng browser bạn quản lý qua thao tác thủ công; không lấy cookie từ trình duyệt |
| API stub → Gói nhanh | Tính năng chưa triển khai | Đây là hành vi đúng V1.1. Xem API_INTEGRATION.md; đừng tìm cách giả lập endpoint/click |
| Nhật ký không có traceback | Chủ ý tránh ghi chi tiết nhạy cảm | Xem mã lỗi và tái hiện với dữ liệu giả; khi phát triển dùng môi trường test riêng để debug |

Mở Nhật ký để xem các sự kiện (tạo nháp mock, skill, render, vault, lịch, lỗi). Không chụp màn hình có API key, không gửi database hoặc vault cho người hỗ trợ. Nếu cần báo lỗi hãy gửi phiên bản, bước tái hiện, mã lỗi và OS đã loại bỏ dữ liệu riêng.

### 7.2. Hạn chế rủi ro tài khoản và tuân thủ chính sách

- Đăng nội dung có giá trị, không spam hoặc lặp nội dung hàng loạt. Đọc chính sách cộng đồng, bản quyền, quảng cáo, nội dung AI và kiếm tiền của từng nền tảng trước khi đăng. Không có công cụ nào bảo đảm chống khóa tài khoản.
- Chỉ sử dụng API chính thức sau khi được cấp quyền/kiểm duyệt, tôn trọng quota và các bước consent. Có lỗi 429/quota hoặc 401/403: dừng, kiểm tra quyền và hướng dẫn của nhà cung cấp; không luân phiên key/tài khoản, proxy, thay đổi fingerprint hoặc dùng cookie bot để né hạn chế.
- Không giả mạo lượt xem, tương tác, danh tính, đánh giá hoặc sự kiện. Không tự tạo quảng cáo/affiliate thiếu công khai. Không lấy lại audio/hình/video/bài viết trái phép.
- Mở Quick Kit rồi tự chọn đúng tài khoản, quyền riêng tư, và kiểm tra yêu cầu công khai AI/tài trợ, nhấn đăng thủ công.
- Khi nền tảng gửi cảnh báo: dừng lịch, đọc thông báo chính thức, giải quyết nguyên nhân và dùng quy trình kháng nghị đáng tin của nền tảng. Không lách chế tài bằng tài khoản khác.
- Đừng dùng trình điều khiển browser auto-click, RPA, trích session cookie, mật khẩu hoặc mã 2FA làm luồng chính. Jitter chỉ phân bổ việc theo thời gian, không né quy định.

Tài liệu chính thức để lập trình adapter trong tương lai:
- [YouTube Data API videos.insert](https://developers.google.com/youtube/data/reference/rest/v3/videos/insert), [YouTube Developer Policies](https://developers.google.com/youtube/terms/developer-policies/)
- [Meta Developer Portal](https://developers.facebook.com/), [Meta Facebook API collection](https://www.postman.com/meta/facebook/documentation/r56bjfd/facebook-api)
- [TikTok Content Posting API](https://developers.tiktok.com/docs/en/content-posting-api-overview), [Direct Post và quyền](https://developers.tiktok.com/docs/en/content-posting-api-get-started)

### 7.3. Checklist thử nghiệm nhóm 1–3 người (không dùng key thật)

Dùng máy test, tài sản tự tạo; không đăng công khai. Đánh dấu PASS/FAIL/SKIP, ghi ngày và máy thử. Tất cả hạng mục liên quan tới security/DPAPI/FFmpeg cần PASS trên Windows trước khi dùng thật.

| ID | Người | Kịch bản | Kỳ vọng |
|---|---|---|---|
| T01 | 1 | Giải nén, chạy start.bat, vào địa chỉ local | Mở UI đủ 6 trang; port bind 127.0.0.1 |
| T02 | 1 | Đổi tiếng Anh rồi về Việt | Label chuyển, giữ cấu hình sau restart |
| T03 | 1 | Tạo, sửa, tắt, bật, nhân bản skill | Hiển thị đúng; không chọn skill tắt |
| T04 | 1 | Import/export skill, thử ID trùng/../vault | JSON chia sẻ không chứa vault; từ chối ID trùng/traversal |
| T05 | 1 | Chọn 1 và 2 skill, preview, sửa nội dung skill sau khi tạo job | Prompt/token ước lượng; snapshot job không đổi |
| T06 | 2 | Render 5 giây không asset | MP4 dọc, phụ đề và gói ZIP xuất hiện; audio im lặng |
| T07 | 2 | Thêm ảnh/clip, voice, nhạc tự có quyền, intro/outro/font/viền | Đúng video, kiểm tra nghe nhìn; no audio gốc của clip |
| T08 | 2 | Render file không hợp lệ hoặc tạm bỏ FFmpeg khỏi PATH test | Lỗi rõ; không có trạng thái rendered giả |
| T09 | 3 | Tạo lịch tương lai 3 nền tảng jitter 15 | 3 thời điểm trong phạm vi, không trùng job/platform |
| T10 | 3 | Chọn API mode cho một nền tảng, chờ tới giờ | ready + thông báo stub; không tự post |
| T11 | 3 | Đợi pending thành ready; bật/tắt tự mở link | Link chính thức đúng; không auto-click/submit |
| T12 | 3 | Dừng server, qua giờ đã đặt, chạy lại | missed, pending tương lai giữ nguyên; không tự gửi bài |
| T13 | 3 | Requeue missed tương lai; hủy một lịch | Các trạng thái đúng; không tạo trùng |
| T14 | 1 | Lưu credential giả, xem file, kiểm tra preset/log, xóa khóa | File .dpapi không plaintext; không có secret trong export/HTTP/log |
| T15 | 1 | Dùng tên host khác hoặc request thay đổi không X-App-Token | Từ chối 403; không có CORS mở |
| T16 | 1 | Import preset có trường token | Từ chối 422; cài đặt cũ còn nguyên |
| T17 | 3 | Kiểm tra kết nối trực tiếp từ máy khác không qua tunnel | Dashboard không vào được từ mạng |
| T18 | Cả nhóm | Thử quy trình chia sẻ skill/preset, không chia sẻ data | Mỗi máy có app, dữ liệu và key riêng |
| T19 | 3 | Tại ready, dùng bài thử riêng tư, tự xác nhận sau khi kiểm tra thật | posted là tự xác nhận, không có provider ID giả |
| T20 | 2 | Chạy test.bat và kiểm tra skip/exit code | Suite pass; test FFmpeg và DPAPI không bị skip trên Windows đủ môi trường |

**Kết quả tại thời điểm bàn giao:** các hạng mục kiểm thử Python/FFmpeg/DPAPI trên Windows cần chạy lại ở máy đã cài dependency. Mã Javascript được kiểm tra cú pháp bằng Node và cấu trúc file/JSON được kiểm tra riêng; xem TEST_REPORT.md để biết rõ phạm vi, không coi bản skeleton đã qua nghiệm thu production.
