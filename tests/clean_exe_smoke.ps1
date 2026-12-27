# Smoke test on a separate fresh Windows runner without a Python/FFmpeg PATH,
# source checkout, or pre-existing Studio data. Only the release files are used.
param([Parameter(Mandatory=$true)][string]$Exe)
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$exePath = (Resolve-Path $Exe).Path
$temp = Join-Path $env:RUNNER_TEMP ("cas-clean-" + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory $temp | Out-Null
$previousPath = $env:PATH
$env:PATH = "$env:SystemRoot\System32;$env:SystemRoot"
foreach ($tool in 'python.exe','ffmpeg.exe','ffprobe.exe') {
    if (Get-Command $tool -ErrorAction SilentlyContinue) { throw "$tool available on isolated PATH" }
}
$env:CREATOR_STUDIO_DATA = "$temp/data"
# Invalid external proxy; only loopback HTTP is permitted by the test client.
$env:HTTP_PROXY = 'http://127.0.0.1:1'
$env:HTTPS_PROXY = 'http://127.0.0.1:1'
$env:ALL_PROXY = 'http://127.0.0.1:1'
$env:NO_PROXY = '127.0.0.1,localhost'
$base = 'http://127.0.0.1:8765'
$start = Start-Process -FilePath $exePath -ArgumentList '--no-browser' -WorkingDirectory $temp -WindowStyle Hidden -PassThru
try {
    $boot = $null
    for ($i=0; $i -lt 180; $i++) {
        if ($start.HasExited) { throw 'EXE exited before boot' }
        try { $boot = Invoke-RestMethod "$base/api/bootstrap" -NoProxy -TimeoutSec 2; break } catch { Start-Sleep -Milliseconds 500 }
    }
    if (!$boot) { throw 'EXE bootstrap timeout' }
    $settings = Invoke-RestMethod "$base/api/settings" -NoProxy
    if ([IO.Path]::GetFullPath($settings.data_folder) -ne [IO.Path]::GetFullPath($env:CREATOR_STUDIO_DATA)) { throw 'Unexpected data directory; aborting.' }
    $status = Invoke-RestMethod "$base/api/ffmpeg" -NoProxy
    if (!$status.available -or $status.source -ne 'bundled') { throw "FFmpeg not bundled: $($status | ConvertTo-Json -Compress)" }
    $headers = @{ 'X-App-Token' = $boot.token }
    $draft = Invoke-RestMethod "$base/api/jobs" -NoProxy -Method Post -Headers $headers -ContentType 'application/json' -Body (@{idea='Isolated Windows render test'; skills=@('hoat-hinh-ke-chuyen'); provider='mock'} | ConvertTo-Json)
    $job = "$base/api/jobs/$($draft.id)"
    Invoke-RestMethod "$job/render" -NoProxy -Method Post -Headers $headers -ContentType 'application/json' -Body '{"duration":5}' | Out-Null
    $render = $null
    for ($i=0; $i -lt 180; $i++) {
        $render = Invoke-RestMethod $job -NoProxy
        if ($render.status -eq 'rendered') { break }
        if ($render.status -eq 'error') { throw 'Bundled FFmpeg render failed' }
        Start-Sleep -Seconds 1
    }
    if (!$render -or $render.status -ne 'rendered') { throw 'Render timeout' }
    Invoke-WebRequest "$job/video" -NoProxy -OutFile "$temp/test.mp4"
    Invoke-WebRequest "$job/pack" -NoProxy -OutFile "$temp/test.zip"
    if ((Get-Item "$temp/test.mp4").Length -lt 1000) { throw 'MP4 missing or too small' }
    $zip = [IO.Compression.ZipFile]::OpenRead("$temp/test.zip")
    try {
        foreach ($name in 'video.mp4','captions.srt','script.txt','caption.txt','hashtags.txt','UPLOAD_LINKS.txt') {
            if (!$zip.GetEntry($name)) { throw "Missing ZIP entry: $name" }
        }
    } finally { $zip.Dispose() }
    if (Test-Path "$env:CREATOR_STUDIO_DATA/tools/ffmpeg.exe") { throw 'Unexpected FFmpeg download' }
    Write-Host 'PASS: fresh isolated Windows runner, EXE only, no Python/FFmpeg on PATH, bundled FFmpeg, offline mock draft, MP4, ZIP.'
} finally {
    if (!$start.HasExited) { & "$env:SystemRoot/System32/taskkill.exe" /PID $start.Id /T /F 2>&1 | Out-Host }
    $env:PATH = $previousPath
}
