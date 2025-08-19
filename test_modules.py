"""
模块功能测试脚本

用于验证AI课件处理工具v4.0各个模块的基本功能。
"""

import sys
import os

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_audio_organizer():
    """测试音频处理模块"""
    print("测试音频处理模块...")
    
    try:
        from audio_organizer import AudioOrganizer, IntervalManager, FileProcessor
        
        # 测试间隔管理器
        print("  - 测试间隔管理器...")
        interval_manager = IntervalManager("test_intervals")
        available_types = interval_manager.get_available_types()
        print(f"    可用间隔类型: {available_types}")
        
        # 测试文件处理器
        print("  - 测试文件处理器...")
        file_processor = FileProcessor("test_src", "test_dst")
        validation = file_processor.validate_source_structure()
        print(f"    源结构验证: {validation}")
        
        print("  ✓ 音频处理模块测试通过")
        return True
        
    except Exception as e:
        print(f"  ✗ 音频处理模块测试失败: {str(e)}")
        return False

def test_subtitle_processor():
    """测试字幕处理模块"""
    print("测试字幕处理模块...")
    
    try:
        from subtitle_processor import SRTParser, TimeCalculator, ContentMerger, SRTGenerator
        
        # 测试SRT解析器
        print("  - 测试SRT解析器...")
        parser = SRTParser()
        print(f"    解析器创建成功")
        
        # 测试时间计算器
        print("  - 测试时间计算器...")
        calculator = TimeCalculator()
        print(f"    时间计算器创建成功")
        
        # 测试内容合并器
        print("  - 测试内容合并器...")
        merger = ContentMerger()
        print(f"    内容合并器创建成功")
        
        # 测试SRT生成器
        print("  - 测试SRT生成器...")
        generator = SRTGenerator()
        print(f"    SRT生成器创建成功")
        
        print("  ✓ 字幕处理模块测试通过")
        return True
        
    except Exception as e:
        print(f"  ✗ 字幕处理模块测试失败: {str(e)}")
        return False

def test_utils():
    """测试工具模块"""
    print("测试工具模块...")
    
    try:
        from utils import ConfigManager, FileUtils
        
        # 测试配置管理器
        print("  - 测试配置管理器...")
        config_manager = ConfigManager()
        config_summary = config_manager.get_config_summary()
        print(f"    配置摘要获取成功: {len(config_summary)} 个配置项")
        
        # 测试文件工具
        print("  - 测试文件工具...")
        file_info = FileUtils.get_file_info(__file__)
        print(f"    文件信息获取成功: {file_info['exists']}")
        
        print("  ✓ 工具模块测试通过")
        return True
        
    except Exception as e:
        print(f"  ✗ 工具模块测试失败: {str(e)}")
        return False

def test_main_application():
    """测试主应用程序"""
    print("测试主应用程序...")
    
    try:
        # 测试导入主程序
        import main
        print("  ✓ 主程序模块导入成功")
        return True
        
    except Exception as e:
        print(f"  ✗ 主程序模块测试失败: {str(e)}")
        return False

def main():
    """主测试函数"""
    print("=" * 50)
    print("AI课件处理工具 v4.0 模块功能测试")
    print("=" * 50)
    
    test_results = []
    
    # 测试各个模块
    test_results.append(("音频处理模块", test_audio_organizer()))
    test_results.append(("字幕处理模块", test_subtitle_processor()))
    test_results.append(("工具模块", test_utils()))
    test_results.append(("主应用程序", test_main_application()))
    
    # 输出测试结果
    print("\n" + "=" * 50)
    print("测试结果汇总")
    print("=" * 50)
    
    passed = 0
    total = len(test_results)
    
    for module_name, result in test_results:
        status = "✓ 通过" if result else "✗ 失败"
        print(f"{module_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n总计: {passed}/{total} 个模块测试通过")
    
    if passed == total:
        print("🎉 所有模块测试通过！")
        return True
    else:
        print("⚠️  部分模块测试失败，请检查错误信息")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 