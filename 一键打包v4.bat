@echo off
chcp 65001 >nul
title AI课件处理工具 v4.0 - 一键打包

echo ========================================
echo AI课件处理工具 v4.0 - 一键打包脚本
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
echo 正在安装依赖包...
pip install pyinstaller

echo.
echo 开始打包exe文件...
python build_v4.py

echo.
echo ========================================
echo 打包完成！
echo 请查看 release 文件夹中的文件
echo ========================================
pause 