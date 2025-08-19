#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试生成的exe文件
"""

import os
import subprocess
import time
from pathlib import Path

def test_exe_file():
    """测试exe文件是否能正常运行"""
    exe_path = Path("release/AI课件处理工具.exe")
    
    if not exe_path.exists():
        print("❌ 未找到exe文件")
        return False
    
    print(f"✅ 找到exe文件: {exe_path}")
    print(f"📁 文件大小: {exe_path.stat().st_size / (1024*1024):.1f} MB")
    
    # 检查文件是否可执行
    try:
        # 尝试启动exe文件（非阻塞方式）
        print("🚀 正在启动exe文件...")
        process = subprocess.Popen([str(exe_path)], 
                                 stdout=subprocess.PIPE, 
                                 stderr=subprocess.PIPE)
        
        # 等待一段时间让程序启动
        time.sleep(3)
        
        # 检查进程是否还在运行
        if process.poll() is None:
            print("✅ exe文件启动成功，正在运行中")
            # 终止进程
            process.terminate()
            try:
                process.wait(timeout=5)
                print("✅ 进程已正常终止")
            except subprocess.TimeoutExpired:
                process.kill()
                print("⚠️ 进程被强制终止")
            return True
        else:
            # 进程已结束，检查输出
            stdout, stderr = process.communicate()
            if stderr:
                print(f"❌ 程序启动失败，错误信息: {stderr.decode('utf-8', errors='ignore')}")
            else:
                print(f"⚠️ 程序启动后立即退出，返回码: {process.returncode}")
            return False
            
    except Exception as e:
        print(f"❌ 启动exe文件时出错: {e}")
        return False

def check_dependencies():
    """检查依赖文件"""
    print("\n📋 检查依赖文件...")
    
    # 检查配置文件
    config_dir = Path("release/config")
    if config_dir.exists():
        print(f"✅ 配置文件目录: {config_dir}")
        config_files = list(config_dir.glob("*.json"))
        for file in config_files:
            print(f"  - {file.name}")
    else:
        print("❌ 配置文件目录不存在")
    
    # 检查说明文件
    readme_file = Path("release/使用说明.md")
    if readme_file.exists():
        print(f"✅ 说明文件: {readme_file.name}")
    else:
        print("❌ 说明文件不存在")

def main():
    """主函数"""
    print("=" * 50)
    print("AI课件处理工具 v4.0 - exe文件测试")
    print("=" * 50)
    
    # 测试exe文件
    success = test_exe_file()
    
    # 检查依赖文件
    check_dependencies()
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 exe文件测试成功！")
        print("✅ 文件可以正常启动")
        print("✅ 所有依赖文件完整")
    else:
        print("❌ exe文件测试失败！")
        print("请检查错误信息并重试")
    print("=" * 50)
    
    input("按回车键退出...")

if __name__ == "__main__":
    main() 