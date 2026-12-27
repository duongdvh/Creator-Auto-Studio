# Creator Auto Studio — Quick start (.exe) / Hướng dẫn nhanh

**Tiếng Việt** | [English](#english)

## Tiếng Việt

1. Mở [GitHub Releases](https://github.com/duongdvh/Creator-Auto-Studio/releases/latest), tải **Creator-Auto-Studio.exe** (Windows x64) và tùy chọn `SHA256SUMS.txt`. Không chọn Source code nếu chỉ muốn chạy.
2. Lưu vào thư mục của bạn (ví dụ Downloads hoặc Documents). Không cần Python, Git, Node.js hoặc quyền administrator. Bản portable không có trình cài đặt. Nếu Windows cảnh báo ứng dụng chưa ký số, hãy kiểm tra đúng repo và SHA-256 trước khi quyết định chạy; không tắt SmartScreen/antivirus.
3. Nhấp đúp EXE. Cửa sổ console và trình duyệt mặc định mở tại **http://127.0.0.1:8765**. Nếu browser không mở, nhập địa chỉ này thủ công. Chỉ chạy một instance.
4. Từ v1.3.0, FFmpeg và FFprobe đã tích hợp sẵn trong EXE. Không cài thêm FFmpeg, không cần PATH hoặc mạng cho render offline. Vào **Cài đặt → FFmpeg** và xác nhận trạng thái tích hợp sẵn. Nếu thiếu, tải lại EXE chính thức và kiểm tra SHA-256; không tắt phần mềm bảo mật. Lần mở đầu có thể mất thêm thời gian để giải nén thành phần bên trong vào thư mục tạm.
5. Vào **Studio**, nhập ý tưởng, chọn 1–2 skill, chọn **Bản mẫu offline** hoặc AI thật. Mở xem prompt, tạo bản nháp, chỉnh kịch bản. Dùng offline không phát sinh phí AI.
6. Chép ảnh/clip/giọng đọc/nhạc bạn có quyền vào thư mục asset hiển thị ở Cài đặt, bấm làm mới. Chọn tài sản hoặc để nền mặc định. Chọn render, đợi hoàn thành, xem video và tải Gói đăng nhanh ZIP.
7. Muốn dùng AI thật: Cài đặt → chọn OpenAI/Gemini/Anthropic → lưu API key. Quay về Studio, chọn provider/model, xem lại prompt và xác nhận chi phí. Gemini TTS cần key Gemini; OpenAI ASR cần key OpenAI. Giọng đọc AI cần được ghi rõ.
8. Muốn upload API: đọc [API_INTEGRATION.md](API_INTEGRATION.md) để tạo client/tokens được cấp quyền; chọn chế độ API ở Cài đặt, lưu, tạo lịch. Đến giờ Ready, xem video, bấm **Kiểm tra và gửi API**, xác minh đúng tài khoản và xác nhận. YouTube tải riêng tư, TikTok vào inbox bản nháp, Facebook Page có thể đăng công khai. Chế độ Quick Kit thủ công luôn có sẵn trước khi upload. Không retry nếu tình trạng Unknown.
9. Đóng app: Ctrl+C trong console hoặc đóng console và chờ tiến trình kết thúc. Đóng tab browser không dừng scheduler. Khi app không chạy, lịch đến giờ sẽ được đánh dấu missed khi mở lại.

### Kiểm tra tệp tải (PowerShell)

```powershell
Get-FileHash .\Creator-Auto-Studio.exe -Algorithm SHA256
Get-Content .\SHA256SUMS.txt
```

So sánh hai mã băm. Nếu khác, xóa bản tải và tải lại từ trang Releases chính thức.

### Dữ liệu và cập nhật

Dữ liệu nằm trong `%LOCALAPPDATA%\CreatorAutoStudio`: SQLite, skills, assets, renders, vault (bản cũ có thể giữ công cụ FFmpeg đã tải, bản mới không sử dụng). Vault DPAPI gắn với Windows user; không gửi key/file .dpapi cho người khác. Dừng app trước khi sao lưu. Khi cập nhật, thay EXE bằng bản mới, giữ dữ liệu; nên sao lưu thư mục dữ liệu trước. Muốn gỡ app, đóng app rồi xóa EXE; chỉ xóa dữ liệu riêng khi chắc chắn không cần nữa. Không chạy bằng admin và không mở port 8765 ra Internet.

## English

1. Open [GitHub Releases](https://github.com/duongdvh/Creator-Auto-Studio/releases/latest), download **Creator-Auto-Studio.exe** for Windows x64, optionally SHA256SUMS.txt. You do not need to download the source code.
2. Save it in your user folder and double-click. No Python, Git, Node.js, administrator, or installer is required. The executable is unsigned: verify the official repository and SHA-256; do not disable security protection.
3. Keep the console open and visit **http://127.0.0.1:8765** in the default browser.
4. Starting in v1.3.0, FFmpeg and FFprobe are bundled inside the EXE. No separate install, PATH change or internet is required for offline rendering. Settings should show Bundled FFmpeg. If missing, re-download the official EXE and verify its hash. Allow extra time for temporary extraction on launch.
5. Studio → enter an idea → select skills → preview → create an offline or AI draft. Edit the script, caption and hashtags. Copy your own licensed assets into the folder shown in Settings, refresh, choose assets, duration and render. Preview the MP4 and export the quick-post ZIP.
6. To use paid APIs, save your own approved credentials in Settings. OpenAI/Gemini/Anthropic produce drafts. Gemini TTS generates a synthetic WAV and OpenAI ASR transcribes a selected recording. Review disclosures, costs and content before confirming.
7. For official uploads, follow [API_INTEGRATION.md](API_INTEGRATION.md). Set channel mode to API, schedule the video, wait for Ready, review the target account and explicitly confirm the upload. YouTube is private, TikTok goes to the inbox, and Facebook Page Reels can be public. Never retry an uncertain result without checking the platform.
8. Stop with Ctrl+C in the console. Closing the browser alone does not stop the local service. Missed times stay missed when the app restarts.

Data lives under `%LOCALAPPDATA%\CreatorAutoStudio` (database, local assets, rendered videos, skills, DPAPI vault; legacy downloads may remain but are not used by the new EXE). Back up the folder while stopped and do not share credentials. Update by replacing the EXE; uninstall by deleting the closed EXE, optionally removing your own runtime data separately. No public server is provided.

See [README.en.md](README.en.md) and [USER_GUIDE.md](USER_GUIDE.md) for source setup, privacy, and troubleshooting.


**Giấy phép / Licensing:** [THIRD_PARTY.md](THIRD_PARTY.md). Tệp FFmpeg-corresponding-source.tar.gz và SHA256SUMS.txt được phát hành cùng EXE. Chỉ cần EXE để chạy; file mã nguồn là tùy chọn. FFmpeg corresponding source and notices are available from the same release; only the EXE is needed to run.
