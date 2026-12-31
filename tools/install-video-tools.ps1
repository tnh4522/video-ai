$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot -Parent
Push-Location $root
try {
    npm.cmd install --no-fund
    if ($LASTEXITCODE) { throw 'Cannot install the Node.js video tools' }
    & "$PSScriptRoot/install-native.ps1"

    $ffmpegBin = Join-Path $root '.tools/ffmpeg-9.1-essentials_build/bin/ffmpeg.exe'
    $seek2mp4Cli = Join-Path $root 'node_modules/seek2mp4/dist/cli.js'
    if (Test-Path $seek2mp4Cli) {
        node $seek2mp4Cli setup --ffmpeg $ffmpegBin
        if ($LASTEXITCODE) {
            Write-Warning 'seek2mp4 setup reported a pending check (for example --apply gpu-preference on dual-GPU laptops). Review the output above and re-run setup.'
        }
    }

    $bootstrap = '.tools/bootstrap/Scripts/python.exe'
    $uv = '.tools/bootstrap/Scripts/uv.exe'
    $videoPython = '.tools/video-env/Scripts/python.exe'
    if (!(Test-Path $bootstrap)) {
        python -m venv .tools/bootstrap
        if ($LASTEXITCODE) { throw 'Cannot create the bootstrap environment' }
    }
    & $bootstrap -m pip install --disable-pip-version-check uv==0.13.14
    if ($LASTEXITCODE) { throw 'Cannot install uv' }
    if (!(Test-Path $videoPython)) {
        $previousInstallDir = $env:UV_PYTHON_INSTALL_DIR
        try {
            $env:UV_PYTHON_INSTALL_DIR = Join-Path $root '.tools/python'
            & $uv venv --managed-python --python 3.12.16 .tools/video-env
            if ($LASTEXITCODE) { throw 'Cannot create the video environment' }
        } finally {
            $env:UV_PYTHON_INSTALL_DIR = $previousInstallDir
        }
    }
    & $uv pip install --python $videoPython -r tools/video-requirements.txt
    if ($LASTEXITCODE) { throw 'Cannot install the Python video tools' }

    $blenderDir = Join-Path $root '.tools/blender-4.5.17-windows-x64'
    $addons = Join-Path $blenderDir 'portable/scripts/addons'
    New-Item -ItemType Directory -Force $addons | Out-Null
    & $videoPython -X utf8 -m blender_mcp.server install-addon --addons-dir $addons
    if ($LASTEXITCODE) { throw 'Cannot install the Blender add-on' }
    & "$blenderDir/blender.exe" -b -noaudio --python-exit-code 1 --python-expr "import bpy; bpy.ops.preferences.addon_enable(module='blender_mcp'); assert 'blender_mcp' in bpy.context.preferences.addons; bpy.ops.wm.save_userpref()"
    if ($LASTEXITCODE) { throw 'Cannot enable the Blender add-on' }
} finally {
    Pop-Location
}
