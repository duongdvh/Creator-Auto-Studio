# Third-party components / Thành phần bên thứ ba

Creator Auto Studio's own application code is MIT licensed. The portable Windows
release includes separate FFmpeg and FFprobe executables (invoked as programs,
not linked into the application), built from upstream source using pinned
vcpkg ports, including libx264 and libass. The resulting FFmpeg programs are
GPL-licensed (GPL-2.0-or-later); bundled libraries retain their respective
licenses. The MIT license does not replace those licenses. No nonfree build
feature is enabled.

- FFmpeg: https://ffmpeg.org/ — https://ffmpeg.org/legal.html
- x264: https://www.videolan.org/developers/x264.html
- libass: https://github.com/libass/libass
- Build recipes: https://github.com/microsoft/vcpkg

Each portable release includes a `FFmpeg-corresponding-source.tar.gz` asset
with the exact source trees, build recipes/patches at the recorded Git revision,
build scripts, list of packages, FFmpeg configuration and third-party notices.
Licenses and build configuration are also embedded next to the executables in
the portable application's temporary extraction directory. Recipients can
inspect that file and obtain the corresponding source free from the same
GitHub release. Build command: run `scripts/build_ffmpeg.ps1` on Windows x64
with MSVC Build Tools and Git (set RUNNER_TEMP to a writable temporary folder
when building outside GitHub Actions).

Mã ứng dụng MIT; FFmpeg/FFprobe là chương trình riêng, có giấy phép GPL cùng
giấy phép của các thư viện. Tệp mã nguồn tương ứng được cung cấp miễn phí
ngay trong trang Releases. Người dùng chỉ cần tải EXE để sử dụng; không cần tải
gói mã nguồn để chạy. Quyền dùng và phân phối mã FFmpeg tuân theo giấy phép
tương ứng; không mặc định áp dụng MIT cho FFmpeg. H.264/AAC có thể chịu các
quy định bằng sáng chế theo khu vực và mục đích sử dụng.
