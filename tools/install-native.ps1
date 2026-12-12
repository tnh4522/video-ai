# Windows x64 portable distributions for the video renderers.
$ErrorActionPreference = 'Stop'
$toolDir = Join-Path (Split-Path $PSScriptRoot -Parent) '.tools'
New-Item -ItemType Directory -Force $toolDir | Out-Null

function Install-Archive($url, $sha256, $executable) {
    if (Test-Path -LiteralPath (Join-Path $toolDir $executable)) { return }
    $file = Join-Path $toolDir ($url.Split('/')[-1])
    curl.exe --fail --location --silent --show-error --retry 3 --output $file $url
    if ($LASTEXITCODE) { throw "Download failed: $url" }
    if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $sha256) {
        throw "Checksum mismatch: $file"
    }
    tar.exe -xf $file -C $toolDir
    if ($LASTEXITCODE -or !(Test-Path -LiteralPath (Join-Path $toolDir $executable))) {
        throw "Extraction failed: $file"
    }
    Remove-Item -LiteralPath $file
}

Install-Archive 'https://github.com/GyanD/codexffmpeg/releases/download/9.1/ffmpeg-9.1-essentials_build.zip' 'b9bbbb3acece000cbeec994f856649354e52c773807841e78908374b24d658fd' 'ffmpeg-9.1-essentials_build/bin/ffprobe.exe'
Install-Archive 'https://download.blender.org/release/Blender4.5/blender-4.5.17-windows-x64.zip' '282b9bfc14065d6341c0d70d83992f80bde09d99e0099bff260c94bbec93803d' 'blender-4.5.17-windows-x64/blender.exe'
