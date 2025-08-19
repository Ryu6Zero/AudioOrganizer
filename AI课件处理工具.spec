# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[('config', 'config')],
    hiddenimports=['tkinter', 'tkinter.ttk', 'src.audio_organizer', 'src.audio_organizer.core', 'src.audio_organizer.interval_manager', 'src.audio_organizer.file_processor', 'src.subtitle_processor', 'src.subtitle_processor.srt_parser', 'src.subtitle_processor.time_calculator', 'src.subtitle_processor.content_merger', 'src.subtitle_processor.srt_generator', 'src.utils', 'src.utils.config_manager', 'src.utils.file_utils'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='AI课件处理工具',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
