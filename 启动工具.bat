@echo off
chcp 65001 >nul
title AI课件音频整理工具

echo ========================================
echo AI课件音频整理工具 v3.0
echo ========================================
echo.

echo 正在启动音频整理工具...
echo.

REM 检查是否存在exe文件
if exist "音频整理工具.exe" (
    echo 使用exe版本启动...
    start "" "音频整理工具.exe"
) else if exist "release\音频整理工具.exe" (
    echo 使用release文件夹中的exe版本启动...
    start "" "release\音频整理工具.exe"
) else (
    echo exe文件不存在，使用Python脚本启动...
    echo 检查Python环境...
    python --version >nul 2>&1
    if errorlevel 1 (
        echo ❌ Python未安装或未添加到PATH
        echo 请先安装Python或使用打包好的exe文件
        pause
        exit /b 1
    )
    
    echo 启动Python版本...
    python organizer.py
)

echo.
echo 工具已启动！
timeout /t 2 >nul