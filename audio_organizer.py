#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
音频文件整理工具
功能：按照指定规律重新整理AI脚本课件音频文件
作者：CodeBuddy
版本：1.0
"""

import os
import shutil
import re
from pathlib import Path
import logging

class AudioOrganizer:
    def __init__(self):
        """初始化音频整理器"""
        # 设置路径
        self.source_path = Path(r"D:\AI制作\脚本用音频")
        self.output_path = Path(r"D:\AI制作\输出音频")
        
        # 文件夹名称映射
        self.folder_mapping = {
            "女音频": "女音频",
            "男音频": "男音频", 
            "中音频": "中音频",
            "间隔音频": "间隔音频"
        }
        
        # 设置日志
        self.setup_logging()
        
    def setup_logging(self):
        """设置日志记录"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('audio_organizer.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
    def check_source_folders(self):
        """检查源文件夹是否存在"""
        self.logger.info("检查源文件夹...")
        
        if not self.source_path.exists():
            raise FileNotFoundError(f"源文件夹不存在: {self.source_path}")
            
        missing_folders = []
        for folder_name in self.folder_mapping.keys():
            folder_path = self.source_path / folder_name
            if not folder_path.exists():
                missing_folders.append(folder_name)
                
        if missing_folders:
            raise FileNotFoundError(f"缺少以下文件夹: {', '.join(missing_folders)}")
            
        self.logger.info("源文件夹检查完成")
        
    def get_audio_files(self):
        """获取所有音频文件"""
        self.logger.info("扫描音频文件...")
        
        audio_files = {
            "女音频": [],
            "男音频": [],
            "中音频": [],
            "间隔音频": []
        }
        
        # 扫描女音频、男音频、中音频文件夹
        for folder_type in ["女音频", "男音频", "中音频"]:
            folder_path = self.source_path / folder_type
            files = []
            
            for file_path in folder_path.glob("*.mp3"):
                # 提取文件编号
                match = re.search(r'AI脚本课件-(\d+)', file_path.stem)
                if match:
                    file_number = int(match.group(1))
                    files.append((file_number, file_path))
                    
            # 按编号排序
            files.sort(key=lambda x: x[0])
            audio_files[folder_type] = files
            
        # 扫描间隔音频文件夹
        interval_folder = self.source_path / "间隔音频"
        interval_file = interval_folder / "间隔.mp3"
        if interval_file.exists():
            audio_files["间隔音频"] = [(0, interval_file)]
        else:
            raise FileNotFoundError("未找到间隔.mp3文件")
            
        self.logger.info(f"找到音频文件: 女音频{len(audio_files['女音频'])}个, "
                        f"男音频{len(audio_files['男音频'])}个, "
                        f"中音频{len(audio_files['中音频'])}个, "
                        f"间隔音频{len(audio_files['间隔音频'])}个")
        
        return audio_files
        
    def create_output_folder(self):
        """创建输出文件夹"""
        if self.output_path.exists():
            self.logger.info("清空现有输出文件夹...")
            shutil.rmtree(self.output_path)
            
        self.output_path.mkdir(parents=True, exist_ok=True)
        self.logger.info(f"创建输出文件夹: {self.output_path}")
        
    def organize_files(self, audio_files):
        """按照规律整理文件"""
        self.logger.info("开始整理音频文件...")
        
        # 获取最大课件编号
        max_count = max(
            len(audio_files["女音频"]),
            len(audio_files["男音频"]), 
            len(audio_files["中音频"])
        )
        
        if max_count == 0:
            raise ValueError("没有找到有效的音频文件")
            
        output_counter = 1
        interval_file = audio_files["间隔音频"][0][1]
        
        # 按照规律处理每个课件编号
        for i in range(max_count):
            course_num = i + 1
            
            # 处理顺序：女音频 -> 男音频 -> 间隔 -> 中音频 -> 女音频 -> 男音频 -> 间隔
            sequence = [
                ("女音频", f"AI脚本课件-{course_num:04d}"),
                ("男音频", f"AI脚本课件-{course_num:04d}"),
                ("间隔", "间隔"),
                ("中音频", f"AI脚本课件-{course_num:04d}"),
                ("女音频", f"AI脚本课件-{course_num:04d}"),
                ("男音频", f"AI脚本课件-{course_num:04d}"),
                ("间隔", "间隔")
            ]
            
            for audio_type, base_name in sequence:
                # 生成输出文件名
                output_filename = f"{output_counter:05d}-{base_name}.mp3"
                output_file_path = self.output_path / output_filename
                
                # 确定源文件
                if audio_type == "间隔":
                    source_file = interval_file
                else:
                    # 查找对应编号的文件
                    found_file = None
                    for file_num, file_path in audio_files[audio_type]:
                        if file_num == course_num:
                            found_file = file_path
                            break
                            
                    if found_file is None:
                        self.logger.warning(f"未找到 {audio_type} 的第 {course_num} 个文件，跳过")
                        output_counter += 1
                        continue
                        
                    source_file = found_file
                
                # 复制文件
                try:
                    shutil.copy2(source_file, output_file_path)
                    self.logger.info(f"复制: {source_file.name} -> {output_filename}")
                except Exception as e:
                    self.logger.error(f"复制文件失败: {source_file} -> {output_file_path}, 错误: {e}")
                    
                output_counter += 1
                
        self.logger.info(f"文件整理完成，共处理 {output_counter - 1} 个文件")
        
    def run(self):
        """运行整理程序"""
        try:
            print("=" * 50)
            print("音频文件整理工具 v1.0")
            print("=" * 50)
            
            # 检查源文件夹
            self.check_source_folders()
            
            # 获取音频文件
            audio_files = self.get_audio_files()
            
            # 创建输出文件夹
            self.create_output_folder()
            
            # 整理文件
            self.organize_files(audio_files)
            
            print("\n" + "=" * 50)
            print("✅ 音频文件整理完成！")
            print(f"📁 输出文件夹: {self.output_path}")
            print("=" * 50)
            
        except Exception as e:
            self.logger.error(f"程序执行失败: {e}")
            print(f"\n❌ 错误: {e}")
            print("请检查日志文件 audio_organizer.log 获取详细信息")
            
        finally:
            input("\n按回车键退出...")

def main():
    """主函数"""
    organizer = AudioOrganizer()
    organizer.run()

if __name__ == "__main__":
    main()