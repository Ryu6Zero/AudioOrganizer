    #!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI课件处理工具 v4.0 打包脚本
使用PyInstaller进行打包
"""

import os
import subprocess
import sys
from pathlib import Path

def install_pyinstaller():
    """安装PyInstaller"""
    print("检查PyInstaller...")
    try:
        import PyInstaller
        print("✅ PyInstaller已安装")
        return True
    except ImportError:
        print("📦 正在安装PyInstaller...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
            print("✅ PyInstaller安装完成")
            return True
        except Exception as e:
            print(f"❌ PyInstaller安装失败: {e}")
            return False

def check_pyinstaller_command():
    """检查PyInstaller命令是否可用"""
    try:
        result = subprocess.run(["pyinstaller", "--version"], 
                              capture_output=True, text=True, timeout=10)
        if result.returncode == 0:
            print(f"✅ PyInstaller命令可用，版本: {result.stdout.strip()}")
            return True
        else:
            print("❌ PyInstaller命令不可用")
            return False
    except FileNotFoundError:
        print("❌ 找不到pyinstaller命令")
        return False
    except Exception as e:
        print(f"❌ 检查PyInstaller命令时出错: {e}")
        return False

def build_exe():
    """构建exe文件"""
    print("开始打包exe文件...")
    
    # 检查PyInstaller命令是否可用
    if not check_pyinstaller_command():
        print("尝试使用python -m PyInstaller...")
        use_module = True
    else:
        use_module = False
    
    # PyInstaller命令参数
    base_cmd = [
        "--onefile",                    # 打包成单个exe文件
        "--windowed",                   # 不显示控制台窗口
        "--name=AI课件处理工具",         # 设置exe文件名
        "--distpath=dist",              # 输出目录
        "--workpath=build",             # 临时文件目录
        "--specpath=.",                 # spec文件位置
        "--add-data=config;config",     # 包含配置文件
        "--hidden-import=tkinter",      # 确保tkinter被包含
        "--hidden-import=tkinter.ttk",  # 确保ttk被包含
        "--hidden-import=src.audio_organizer",  # 音频处理模块
        "--hidden-import=src.audio_organizer.core",  # 音频核心模块
        "--hidden-import=src.audio_organizer.interval_manager",  # 间隔管理模块
        "--hidden-import=src.audio_organizer.file_processor",  # 文件处理模块
        "--hidden-import=src.subtitle_processor",  # 字幕处理模块
        "--hidden-import=src.subtitle_processor.srt_parser",  # SRT解析模块
        "--hidden-import=src.subtitle_processor.time_calculator",  # 时间计算模块
        "--hidden-import=src.subtitle_processor.content_merger",  # 内容合并模块
        "--hidden-import=src.subtitle_processor.srt_generator",  # SRT生成模块
        "--hidden-import=src.utils",  # 工具模块
        "--hidden-import=src.utils.config_manager",  # 配置管理模块
        "--hidden-import=src.utils.file_utils",  # 文件工具模块
        "main.py"                       # 主程序文件
    ]
    
    # 构建完整命令
    if use_module:
        cmd = [sys.executable, "-m", "PyInstaller"] + base_cmd
    else:
        cmd = ["pyinstaller"] + base_cmd
    
    # 如果有图标文件，添加图标参数
    if Path("icon.ico").exists():
        icon_index = cmd.index("main.py")
        cmd.insert(icon_index, "--icon=icon.ico")
        print("✅ 使用自定义图标: icon.ico")
    else:
        print("⚠️ 未找到icon.ico文件，将使用默认图标")
    
    try:
        print(f"执行命令: {' '.join(cmd)}")
        # 执行打包命令
        result = subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=600)
        print("✅ 打包成功！")
        print(f"📁 exe文件位置: {Path('dist/AI课件处理工具.exe').absolute()}")
        
        # 创建发布文件夹
        release_dir = Path("release")
        release_dir.mkdir(exist_ok=True)
        
        # 复制exe文件到发布文件夹
        exe_source = Path("dist/AI课件处理工具.exe")
        exe_target = release_dir / "AI课件处理工具.exe"
        
        if exe_source.exists():
            import shutil
            shutil.copy2(exe_source, exe_target)
            
            # 复制说明文件
            readme_target = release_dir / "使用说明.md"
            shutil.copy2("README.md", readme_target)
            
            # 复制配置文件
            config_target = release_dir / "config"
            if Path("config").exists():
                if config_target.exists():
                    shutil.rmtree(config_target)
                shutil.copytree("config", config_target)
            
            print(f"📦 发布包已准备完成: {release_dir.absolute()}")
            print("包含文件:")
            print("  - AI课件处理工具.exe")
            print("  - 使用说明.md")
            print("  - config/ (配置文件)")
            return True
        else:
            print("❌ 未找到生成的exe文件")
            return False
        
    except subprocess.TimeoutExpired:
        print("❌ 打包超时（超过10分钟），请检查系统资源")
        return False
    except subprocess.CalledProcessError as e:
        print(f"❌ 打包失败，返回码: {e.returncode}")
        if e.stdout:
            print(f"标准输出: {e.stdout}")
        if e.stderr:
            print(f"错误输出: {e.stderr}")
        return False
    except Exception as e:
        print(f"❌ 打包过程出错: {e}")
        return False

def main():
    """主函数"""
    print("=" * 50)
    print("AI课件处理工具 v4.0 - 打包脚本")
    print("=" * 50)
    
    # 检查主程序文件
    if not Path("main.py").exists():
        print("❌ 未找到主程序文件 main.py")
        input("按回车键退出...")
        return
    
    # 检查配置文件
    if not Path("config").exists():
        print("⚠️ 未找到config文件夹，将创建默认配置")
        Path("config").mkdir(exist_ok=True)
    
    # 安装PyInstaller
    if not install_pyinstaller():
        print("❌ PyInstaller安装失败，无法继续打包")
        input("按回车键退出...")
        return
    
    # 构建exe
    success = build_exe()
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 打包完成！")
        print("可以在 release 文件夹中找到 AI课件处理工具.exe")
    else:
        print("❌ 打包失败！")
        print("请检查错误信息并重试")
    print("=" * 50)
    
    input("按回车键退出...")

if __name__ == "__main__":
    main() 