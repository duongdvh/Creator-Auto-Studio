# Build the exact separately licensed FFmpeg binaries from source on Windows x64.
# Requires MSVC C++ build tools, git, and access to the pinned upstream sources.
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$root = (Resolve-Path "$PSScriptRoot/..").Path
$revision = '42b4d1e6837c17c1208345c539dc3589fa184084'
$work = Join-Path $env:RUNNER_TEMP "cas-ffmpeg-vcpkg"
if (Test-Path $work) { throw "Build directory already exists: $work" }
git init $work
git -C $work remote add origin https://github.com/microsoft/vcpkg.git
git -C $work fetch --depth=1 origin $revision
git -C $work checkout --detach FETCH_HEAD
if ((git -C $work rev-parse HEAD) -ne $revision) { throw 'Unexpected vcpkg revision' }

& "$work/bootstrap-vcpkg.bat" -disableMetrics
if ($LASTEXITCODE -ne 0) { throw 'vcpkg bootstrap failed' }
# GitLab rate-limits shared runner addresses. Use the corresponding GitHub
# mirrors, verify their exact pinned Git commit IDs, and maintain vcpkg patches.
New-Item -ItemType Directory -Force "$work/downloads" | Out-Null
function Add-PinnedMirror($port, $repo, $commit) {
    $checkout = "$env:RUNNER_TEMP/cas-mirror-$port"
    git init $checkout
    git -C $checkout remote add origin "https://github.com/$repo.git"
    git -C $checkout fetch --depth=1 origin $commit
    if ((git -C $checkout rev-parse FETCH_HEAD) -ne $commit) { throw "Wrong source commit for $port" }
    $archive = "$work/downloads/cas-$port.tar.gz"
    git -C $checkout archive --format=tar.gz "--prefix=$port/" "--output=$archive" $commit
    $file = "$work/ports/$port/portfile.cmake"
    $content = [IO.File]::ReadAllText($file)
    $pattern = '(?ms)^vcpkg_from_gitlab\(.*?^    PATCHES'
    if ([regex]::Matches($content, $pattern).Count -ne 1) { throw "Unexpected port recipe: $port" }
    $replacement = 'vcpkg_extract_source_archive(SOURCE_PATH' + "`n" + '    ARCHIVE "${DOWNLOADS}/cas-' + $port + '.tar.gz"' + "`n    PATCHES"
    [IO.File]::WriteAllText($file, [regex]::Replace($content, $pattern, [System.Text.RegularExpressions.MatchEvaluator]{param($m) $replacement}), [Text.UTF8Encoding]::new($false))
    "$repo $commit $(Get-FileHash $archive -Algorithm SHA256 | Select-Object -ExpandProperty Hash)" | Add-Content -Encoding utf8 "$work/downloads/CAS_MIRRORS.txt"
}
Add-PinnedMirror 'freetype' 'freetype/freetype' '37515cf56ba3349656049edbed89ffc6f6466f2d'
Add-PinnedMirror 'x264' 'mirror/x264' 'b35605ace3ddf7c1a5d67a2eb553f034aef41d55'
$env:VCPKG_DISABLE_METRICS = '1'
$env:VCPKG_BINARY_SOURCES = 'clear'
$features = 'ffmpeg[ass,avcodec,avdevice,avfilter,avformat,ffmpeg,ffprobe,gpl,swresample,swscale,x264,zlib]'
& "$work/vcpkg.exe" install $features --classic --triplet=x64-windows-static --host-triplet=x64-windows "--overlay-triplets=$root/scripts/triplets" --binarysource=clear --vcpkg-root=$work
if ($LASTEXITCODE -ne 0) { throw 'FFmpeg build failed' }

$target = "$root/vendor/ffmpeg"
$dist = "$root/dist"
New-Item -ItemType Directory -Force $target, $dist, "$target/licenses" | Out-Null
$prefix = "$work/installed/x64-windows-static"
foreach ($name in 'ffmpeg.exe', 'ffprobe.exe') {
    Copy-Item "$prefix/tools/ffmpeg/$name" "$target/$name"
}
& "$target/ffmpeg.exe" -version
& "$target/ffprobe.exe" -version
$filters = & "$target/ffmpeg.exe" -hide_banner -filters | Out-String
$encoders = & "$target/ffmpeg.exe" -hide_banner -encoders | Out-String
if ($filters -notmatch '\bsubtitles\b' -or $encoders -notmatch '\blibx264\b') {
    throw 'FFmpeg lacks required libass or libx264'
}
$version = & "$target/ffmpeg.exe" -version | Out-String
if ($version -notmatch '--enable-gpl' -or $version -match '--enable-nonfree') {
    throw 'Unexpected FFmpeg licensing configuration'
}
$version | Set-Content -Encoding utf8 "$target/BUILD_INFO.txt"
Copy-Item "$root/THIRD_PARTY.md" "$target/THIRD_PARTY.md"
foreach ($pkg in Get-ChildItem "$prefix/share" -Directory) {
    if (Test-Path "$($pkg.FullName)/copyright") {
        Copy-Item "$($pkg.FullName)/copyright" "$target/licenses/$($pkg.Name).txt"
    }
}
if (!(Test-Path "$target/licenses/ffmpeg.txt") -or !(Test-Path "$target/licenses/x264.txt") -or !(Test-Path "$target/licenses/libass.txt")) {
    throw "Required third-party notices missing"
}

# Corresponding source: the exact patched source trees compiled by vcpkg,
# all pinned port recipes/patches/toolchain scripts and release build scripts.
# Binary cache is deliberately disabled so that these sources are always present.
$source = "$env:RUNNER_TEMP/cas-ffmpeg-source"
New-Item -ItemType Directory -Force $source, "$source/sources", "$source/build" | Out-Null
git -C $work archive --format=zip "--output=$source/vcpkg-$revision.zip" HEAD
New-Item -ItemType Directory -Force "$source/overrides" | Out-Null
foreach ($port in 'freetype','x264') {
    Copy-Item "$work/ports/$port" "$source/overrides/$port" -Recurse
    Copy-Item "$work/downloads/cas-$port.tar.gz" "$source/overrides/"
}
Copy-Item "$work/downloads/CAS_MIRRORS.txt" "$source/overrides/"
& "$work/vcpkg.exe" list "--vcpkg-root=$work" | Set-Content -Encoding utf8 "$source/PACKAGES.txt"
Copy-Item "$root/scripts/build_ffmpeg.ps1", "$root/THIRD_PARTY.md" "$source/build"
Copy-Item "$root/scripts/triplets" "$source/build/triplets" -Recurse
Copy-Item "$target/licenses" "$source/licenses" -Recurse
Copy-Item "$target/BUILD_INFO.txt" "$source/BUILD_INFO.txt"
foreach ($port in Get-ChildItem "$work/buildtrees" -Directory) {
    if (Test-Path "$($port.FullName)/src") {
        $dest = "$source/sources/$($port.Name)"
        New-Item -ItemType Directory -Force $dest | Out-Null
        Copy-Item "$($port.FullName)/src/*" $dest -Recurse -Force
    }
}
foreach ($port in 'ffmpeg','x264','libass','freetype','fribidi','harfbuzz') {
    if (!(Test-Path "$source/sources/$port") -or !(Get-ChildItem "$source/sources/$port" -Force | Select-Object -First 1)) {
        throw "Corresponding source missing: $port"
    }
}
# Archive with tar/deflate rather than Compress-Archive (which omits dotfiles).
# Native Windows tar.exe may crash on large source trees. Python supports PAX
# long paths, dotfiles and gzip verification without depending on libarchive.
python -c 'import sys,tarfile; src,dst=sys.argv[1:3]; f=tarfile.open(dst,"w:gz",format=tarfile.PAX_FORMAT,compresslevel=5); f.add(src,arcname="."); f.close(); f=tarfile.open(dst,"r:gz"); names=f.getnames(); f.close(); assert any(n.lstrip("./").startswith("sources/ffmpeg/") for n in names) and any(n.lstrip("./").startswith("sources/x264/") for n in names), "Missing source files"' "$source" "$dist/FFmpeg-corresponding-source.tar.gz"
if ($LASTEXITCODE -ne 0) { throw 'Source archive creation or verification failed' }
Get-Item "$target/ffmpeg.exe", "$target/ffprobe.exe", "$dist/FFmpeg-corresponding-source.tar.gz"
