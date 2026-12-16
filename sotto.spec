from pathlib import Path

from PyInstaller.utils.hooks import collect_all


root = Path(SPECPATH)
datas = []
binaries = []
hiddenimports = [
    "mlx_whisper",
    "mlx",
    "mlx.core",
    "silero_vad",
    "sounddevice",
]

for package in ("mlx_whisper", "mlx", "silero_vad"):
    package_datas, package_binaries, package_hiddenimports = collect_all(package)
    datas += package_datas
    binaries += package_binaries
    hiddenimports += package_hiddenimports

analysis = Analysis(
    [str(root / "sotto" / "main.py")],
    pathex=[str(root)],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        "PySide6.QtWebEngineCore",
        "PySide6.QtWebEngineWidgets",
        "PySide6.QtWebChannel",
    ],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(analysis.pure)
app_executable = EXE(
    pyz,
    analysis.scripts,
    [],
    exclude_binaries=True,
    name="Sotto",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,
    argv_emulation=False,
    target_arch="arm64",
    codesign_identity=None,
    entitlements_file=None,
)
collected = COLLECT(
    app_executable,
    analysis.binaries,
    analysis.datas,
    strip=False,
    upx=False,
    name="Sotto",
)
bundle = BUNDLE(
    collected,
    name="Sotto.app",
    icon=str(root / "assets" / "Sotto.icns"),
    bundle_identifier="io.github.joshua-0719.sotto",
    info_plist={
        "CFBundleDisplayName": "Sotto",
        "CFBundleName": "Sotto",
        "NSMicrophoneUsageDescription": "Sotto records audio while you dictate notes.",
        "NSAppleEventsUsageDescription": "Sotto pastes transcribed text into the active app.",
    },
)