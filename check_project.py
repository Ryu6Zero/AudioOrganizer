#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
项目完整性检查脚本
检查所有必要文件是否存在，并验证基本功能
"""

import os
import sys
from pathlib import Path

def check_files():
    """检查项目文件完整性"""
    print("检查项目文件...")
    
    required_files = {
        "organizer.py": "主程序文件（图形界面版本）",
        "audio_organizer.py": "命令行版本程序文件",
        "build_exe.py": "打包脚本",
        "requirements.txt": "依赖包列表",
        "README.md": "项目说明文档",
        "一键打包.bat": "自动打包批处理文件",
        "启动工具.bat": "快速启动脚本",
        "test_tool.py": "测试工具脚本"
    }
    
    missing_files = []
    existing_files = []
    
    for filename, description in required_files.items():
        if Path(filename).exists():
            existing_files.append((filename, description))
            print(f"✅ {filename} - {description}")
        else:
            missing_files.append((filename, description))
            print(f"❌ {filename} - {description} (缺失)")
    
    print(f"\n文件检查结果:")
    print(f"✅ 存在文件: {len(existing_files)} 个")
    print(f"❌ 缺失文件: {len(missing_files)} 个")
    
    return len(missing_files) == 0

def check_python_env():
    """检查Python环境"""
    print("\n检查Python环境...")
    
    # 检查Python版本
    version = sys.version_info
    print(f"Python版本: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 6):
        print("❌ Python版本过低，建议使用Python 3.6或更高版本")
        return False
    else:
        print("✅ Python版本符合要求")
    
    # 检查tkinter
    try:
        import tkinter
        print("✅ tkinter模块可用")
    except ImportError:
        print("❌ tkinter模块不可用，请安装tkinter")
        return False
    
    return True

def check_target_paths():
    """检查目标路径"""
    print("\n检查目标路径...")
    
    # 检查源路径
    source_path = Path(r"D:\AI制作\脚本用音频")
    if source_path.exists():
        print(f"✅ 源路径存在: {source_path}")
        
        # 检查子文件夹
        required_folders = ["女音频", "男音频", "中音频", "间隔音频"]
        for folder in required_folders:
            folder_path = source_path / folder
            if folder_path.exists():
                print(f"  ✅ {folder} 文件夹存在")
            else:
                print(f"  ❌ {folder} 文件夹不存在")
    else:
        print(f"⚠️ 源路径不存在: {source_path}")
        print("   这是正常的，程序运行时会检查此路径")
    
    # 检查输出路径的父目录
    output_parent = Path(r"D:\AI制作")
    if output_parent.exists():
        print(f"✅ 输出路径父目录存在: {output_parent}")
    else:
        print(f"⚠️ 输出路径父目录不存在: {output_parent}")
        print("   程序运行时会自动创建")

def run_basic_test():
    """运行基本功能测试"""
    print("\n运行基本功能测试...")
    
    try:
        # 尝试导入主程序模块
        sys.path.insert(0, '.')
        
        # 测试导入
        print("测试模块导入...")
        import organizer
        print("✅ organizer.py 模块导入成功")
        
        import audio_organizer
        print("✅ audio_organizer.py 模块导入成功")
        
        return True
        
    except Exception as e:
        print(f"❌ 模块导入失败: {e}")
        return False

def main():
    """主函数"""
    print("=" * 60)
    print("AI课件音频整理工具 - 项目完整性检查")
    print("=" * 60)
    
    all_good = True
    
    # 检查文件
    if not check_files():
        all_good = False
    
    # 检查Python环境
    if not check_python_env():
        all_good = False
    
    # 检查目标路径
    check_target_paths()
    
    # 运行基本测试
    if not run_basic_test():
        all_good = False
    
    print("\n" + "=" * 60)
    if all_good:
        print("🎉 项目检查完成！所有核心组件正常")
        print("你可以:")
        print("1. 运行 '启动工具.bat' 启动程序")
        print("2. 运行 '一键打包.bat' 打包exe文件")
        print("3. 运行 'python test_tool.py' 创建测试文件")
    else:
        print("⚠️ 项目检查发现问题，请根据上述提示进行修复")
    print("=" * 60)

if __name__ == "__main__":
    main()
    input("\n按回车键退出...")