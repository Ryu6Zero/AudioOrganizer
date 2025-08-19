#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
音频整理工具测试脚本
用于创建测试文件和验证工具功能
"""

import os
import shutil
from pathlib import Path

def create_test_files():
    """创建测试用的音频文件结构"""
    print("正在创建测试文件结构...")
    
    # 测试路径
    test_base = Path("test_audio")
    source_path = test_base / "脚本用音频"
    
    # 创建文件夹结构
    folders = ["女音频", "男音频", "中音频", "间隔音频"]
    for folder in folders:
        folder_path = source_path / folder
        folder_path.mkdir(parents=True, exist_ok=True)
        print(f"✓ 创建文件夹: {folder_path}")
    
    # 创建测试音频文件（空文件，仅用于测试）
    for i in range(1, 6):  # 创建5个测试文件
        filename = f"AI脚本课件-{i:04d}.mp3"
        
        # 为女音频、男音频、中音频创建文件
        for folder in ["女音频", "男音频", "中音频"]:
            file_path = source_path / folder / filename
            file_path.write_text(f"测试音频文件 - {folder} - {filename}")
            print(f"✓ 创建文件: {file_path}")
    
    # 创建间隔音频文件
    interval_file = source_path / "间隔音频" / "间隔.mp3"
    interval_file.write_text("测试间隔音频文件")
    print(f"✓ 创建文件: {interval_file}")
    
    print(f"\n测试文件创建完成！")
    print(f"测试路径: {source_path.absolute()}")
    print("\n你可以:")
    print("1. 修改 organizer.py 中的源路径为测试路径")
    print("2. 或者将测试文件复制到正式路径进行测试")

def clean_test_files():
    """清理测试文件"""
    test_base = Path("test_audio")
    if test_base.exists():
        shutil.rmtree(test_base)
        print("✓ 测试文件已清理")
    else:
        print("⚠ 没有找到测试文件")

def main():
    """主函数"""
    print("=" * 50)
    print("音频整理工具 - 测试脚本")
    print("=" * 50)
    
    while True:
        print("\n请选择操作:")
        print("1. 创建测试文件")
        print("2. 清理测试文件")
        print("3. 退出")
        
        choice = input("\n请输入选择 (1-3): ").strip()
        
        if choice == "1":
            create_test_files()
        elif choice == "2":
            clean_test_files()
        elif choice == "3":
            print("退出测试脚本")
            break
        else:
            print("❌ 无效选择，请重新输入")

if __name__ == "__main__":
    main()