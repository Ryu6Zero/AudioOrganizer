@echo off
chcp 65001 >nul
title 音频整理工具 - 简单打包

echo ========================================
echo 音频整理工具 - 简单打包脚本
echo ========================================
echo.

echo 正在检查Python环境...
python --version
if errorlevel 1 (
    echo ❌ Python未安装或未添加到PATH
    echo 请先安装Python 3.6或更高版本
    pause
    exit /b 1
)

echo.
echo 正在安装PyInstaller...
pip install pyinstaller

echo.
echo 开始打包exe文件...
echo 这可能需要几分钟时间，请耐心等待...
echo.

REM 使用最简单的打包命令
python -m PyInstaller --onefile --windowed --name=音频整理工具 organizer.py

if exist "dist\音频整理工具.exe" (
    echo.
    echo ✅ 打包成功！
    echo.
    
    REM 创建release文件夹并复制文件
    if not exist "release" mkdir release
    copy "dist\音频整理工具.exe" "release\"
    copy "README.md" "release\使用说明.md"
    
    echo 📦 发布文件已准备完成:
    echo   - release\音频整理工具.exe
    echo   - release\使用说明.md
    echo.
    echo 🎉 打包完成！可以分发release文件夹中的文件
    
    REM 询问是否打开release文件夹
    set /p open_folder="是否打开release文件夹？(y/n): "
    if /i "%open_folder%"=="y" (
        start "" "release"
    )
) else (
    echo.
    echo ❌ 打包失败！未找到生成的exe文件
    echo 请检查错误信息并重试
)

echo.
echo ========================================
pause