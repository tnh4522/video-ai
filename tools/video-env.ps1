$videoRoot = Split-Path $PSScriptRoot -Parent
$ffmpegDir = Join-Path $videoRoot '.tools/ffmpeg-9.1-essentials_build/bin'
$blenderDir = Join-Path $videoRoot '.tools/blender-4.5.17-windows-x64'
$env:HYPERFRAMES_FFMPEG_PATH = Join-Path $ffmpegDir 'ffmpeg.exe'
$env:HYPERFRAMES_FFPROBE_PATH = Join-Path $ffmpegDir 'ffprobe.exe'
$env:SEEK2MP4_FFMPEG = Join-Path $ffmpegDir 'ffmpeg.exe'
$videoPaths = @($ffmpegDir, $blenderDir, (Join-Path $videoRoot 'node_modules/.bin'))
$env:Path = (($videoPaths + ($env:Path -split ';' | Where-Object { $_ -notin $videoPaths })) -join ';')

function manimgl { & "$videoRoot/.tools/video-env/Scripts/python.exe" -X utf8 -m manimlib @args }
