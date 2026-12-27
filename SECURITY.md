# Security policy / Chính sách bảo mật

Creator Auto Studio is a single-operator, local-first application. Never expose port 8765
to the internet, LAN or a public reverse proxy. Do not store passwords, browser cookies,
API secrets or personal videos in this repository. Use Windows DPAPI for approved API
credentials; custom prompts and other project data remain unencrypted and must be protected
by your Windows account and disk controls.

If you find a vulnerability, use GitHub's private vulnerability reporting if enabled;
otherwise contact the repository owner privately via their GitHub profile. Do not post
credentials, personal paths, databases, vault files, or raw provider responses in a public issue.
Describe reproduction steps using fake data, the commit, and expected versus actual behavior.

Ứng dụng dành cho một người điều khiển trên máy riêng; không mở port ra Internet hoặc dùng
chung VPS không tin cậy. Không commit key/token/cookie, DB, video hay dữ liệu cá nhân.
Khi có lỗi bảo mật, báo riêng cho chủ repo; không đăng bí mật vào Issues công khai.
Nếu nghi ngờ khóa bị lộ, thu hồi và thay khóa ngay tại nhà cung cấp.

No social-platform posting API is enabled in this version. Manual publishing, local
rendering and demonstration content are the supported scope.

