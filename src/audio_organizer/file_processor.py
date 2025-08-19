"""
音频文件处理器

负责扫描、验证和处理音频文件，包括文件命名验证、
数量检测和文件复制等操作。
"""

import os
import shutil
import re
from typing import Dict, List, Tuple, Optional
from .interval_manager import IntervalManager


class FileProcessor:
    """音频文件处理器"""
    
    def __init__(self, src_dir: str, dst_dir: str):
        """
        初始化文件处理器
        
        Args:
            src_dir: 源文件夹路径
            dst_dir: 目标文件夹路径
        """
        self.src_dir = src_dir
        self.dst_dir = dst_dir
        self.required_folders = ["女音频", "男音频", "中音频", "间隔音频"]
        self.interval_manager = IntervalManager(os.path.join(src_dir, "间隔音频"))
    
    def validate_source_structure(self) -> Dict[str, bool]:
        """验证源文件夹结构"""
        validation_result = {}
        for folder in self.required_folders:
            folder_path = os.path.join(self.src_dir, folder)
            validation_result[folder] = os.path.exists(folder_path)
        return validation_result
    
    def get_missing_folders(self) -> List[str]:
        """获取缺失的文件夹"""
        validation = self.validate_source_structure()
        return [folder for folder, exists in validation.items() if not exists]
    
    def scan_audio_files(self, folder_name: str) -> List[str]:
        """
        扫描指定文件夹中的音频文件
        
        Args:
            folder_name: 文件夹名称
            
        Returns:
            音频文件列表
        """
        folder_path = os.path.join(self.src_dir, folder_name)
        if not os.path.exists(folder_path):
            return []
        
        audio_files = []
        for file in os.listdir(folder_path):
            if file.endswith('.mp3') and file.startswith('AI脚本课件-'):
                audio_files.append(file)
        
        return sorted(audio_files)
    
    def extract_file_number(self, filename: str) -> Optional[int]:
        """
        从文件名中提取编号
        
        Args:
            filename: 文件名
            
        Returns:
            文件编号，如果格式不正确则返回None
        """
        pattern = r'AI脚本课件-(\d{4})\.mp3'
        match = re.match(pattern, filename)
        if match:
            return int(match.group(1))
        return None
    
    def get_max_file_number(self) -> int:
        """获取最大的文件编号"""
        max_number = 0
        
        for folder in ["女音频", "男音频", "中音频"]:
            files = self.scan_audio_files(folder)
            for file in files:
                number = self.extract_file_number(file)
                if number and number > max_number:
                    max_number = number
        
        return max_number
    
    def get_file_numbers_range(self, start: int, end: int) -> List[int]:
        """
        获取指定范围内的文件编号
        
        Args:
            start: 开始编号
            end: 结束编号
            
        Returns:
            文件编号列表
        """
        return list(range(start, end + 1))
    
    def validate_audio_files(self, file_numbers: List[int]) -> Dict[int, Dict[str, bool]]:
        """
        验证指定编号的音频文件是否存在
        
        Args:
            file_numbers: 文件编号列表
            
        Returns:
            验证结果字典
        """
        validation_result = {}
        
        for number in file_numbers:
            filename = f"AI脚本课件-{number:04d}.mp3"
            validation_result[number] = {
                'female': os.path.exists(os.path.join(self.src_dir, "女音频", filename)),
                'male': os.path.exists(os.path.join(self.src_dir, "男音频", filename)),
                'chinese': os.path.exists(os.path.join(self.src_dir, "中音频", filename))
            }
        
        return validation_result
    
    def create_output_directory(self) -> bool:
        """创建输出目录"""
        try:
            if os.path.exists(self.dst_dir):
                # 清空现有目录
                shutil.rmtree(self.dst_dir)
            os.makedirs(self.dst_dir, exist_ok=True)
            return True
        except Exception as e:
            print(f"创建输出目录失败: {e}")
            return False
    
    def copy_audio_file(self, src_file: str, dst_filename: str) -> bool:
        """
        复制音频文件
        
        Args:
            src_file: 源文件路径
            dst_filename: 目标文件名
            
        Returns:
            是否复制成功
        """
        try:
            dst_path = os.path.join(self.dst_dir, dst_filename)
            shutil.copy2(src_file, dst_path)
            return True
        except Exception as e:
            print(f"复制文件失败 {src_file} -> {dst_filename}: {e}")
            return False
    
    def copy_interval_file(self, interval_type: str, dst_filename: str) -> bool:
        """
        复制间隔音频文件
        
        Args:
            interval_type: 间隔类型
            dst_filename: 目标文件名
            
        Returns:
            是否复制成功
        """
        if interval_type == 'none':
            # 无间隔：创建空文件或跳过
            print(f"跳过无间隔: {dst_filename}")
            return True  # 返回成功，但不创建文件
        
        interval_file = self.interval_manager.get_interval_file(interval_type)
        if not interval_file:
            print(f"间隔文件不存在: {interval_type}")
            return False
        
        return self.copy_audio_file(interval_file, dst_filename)
    
    def generate_output_filename(self, sequence_number: int, audio_type: str, 
                                file_number: int, interval_type: str = None) -> str:
        """
        生成输出文件名
        
        Args:
            sequence_number: 序列号
            audio_type: 音频类型 ('female', 'male', 'chinese')
            file_number: 文件编号
            interval_type: 间隔类型（如果是间隔文件）
            
        Returns:
            输出文件名
        """
        if interval_type:
            # 间隔文件
            if interval_type == 'none':
                return f"{sequence_number:05d}-间隔(无间隔).mp3"
            else:
                interval_name = self.interval_manager.interval_types.get(interval_type, interval_type)
                return f"{sequence_number:05d}-间隔({interval_name.replace('.mp3', '')}).mp3"
        else:
            # 音频文件
            type_names = {
                'female': '女',
                'male': '男',
                'chinese': '中'
            }
            type_name = type_names.get(audio_type, audio_type)
            return f"{sequence_number:05d}-AI脚本课件-{file_number:04d}({type_name}).mp3"
    
    def get_processing_plan(self, file_numbers: List[int], custom_strategy: Optional[Dict] = None) -> List[Dict]:
        """
        生成处理计划
        
        Args:
            file_numbers: 文件编号列表
            custom_strategy: 用户自定义间隔策略
            
        Returns:
            处理计划列表
        """
        processing_plan = []
        sequence_number = 1
        
        for file_number in file_numbers:
            # 每个文件编号生成11个输出文件
            filename = f"AI脚本课件-{file_number:04d}.mp3"
            
            # 1. 女音频
            processing_plan.append({
                'sequence': sequence_number,
                'type': 'audio',
                'audio_type': 'female',
                'file_number': file_number,
                'src_file': os.path.join(self.src_dir, "女音频", filename),
                'dst_filename': self.generate_output_filename(sequence_number, 'female', file_number)
            })
            sequence_number += 1
            
            # 2. 间隔（女音频后）
            interval_type, _ = self.interval_manager.get_interval_for_position(sequence_number, custom_strategy)
            processing_plan.append({
                'sequence': sequence_number,
                'type': 'interval',
                'interval_type': interval_type,
                'dst_filename': self.generate_output_filename(sequence_number, None, None, interval_type)
            })
            sequence_number += 1
            
            # 3. 男音频
            processing_plan.append({
                'sequence': sequence_number,
                'type': 'audio',
                'audio_type': 'male',
                'file_number': file_number,
                'src_file': os.path.join(self.src_dir, "男音频", filename),
                'dst_filename': self.generate_output_filename(sequence_number, 'male', file_number)
            })
            sequence_number += 1
            
            # 4. 间隔（男音频后）
            interval_type, _ = self.interval_manager.get_interval_for_position(sequence_number, custom_strategy)
            processing_plan.append({
                'sequence': sequence_number,
                'type': 'interval',
                'interval_type': interval_type,
                'dst_filename': self.generate_output_filename(sequence_number, None, None, interval_type)
            })
            sequence_number += 1
            
            # 5. 中音频
            processing_plan.append({
                'sequence': sequence_number,
                'type': 'audio',
                'audio_type': 'chinese',
                'file_number': file_number,
                'src_file': os.path.join(self.src_dir, "中音频", filename),
                'dst_filename': self.generate_output_filename(sequence_number, 'chinese', file_number)
            })
            sequence_number += 1
            
            # 6. 间隔（中音频后）
            interval_type, _ = self.interval_manager.get_interval_for_position(sequence_number, custom_strategy)
            processing_plan.append({
                'sequence': sequence_number,
                'type': 'interval',
                'interval_type': interval_type,
                'dst_filename': self.generate_output_filename(sequence_number, None, None, interval_type)
            })
            sequence_number += 1
            
            # 7. 女音频（第二次）
            processing_plan.append({
                'sequence': sequence_number,
                'type': 'audio',
                'audio_type': 'female',
                'file_number': file_number,
                'src_file': os.path.join(self.src_dir, "女音频", filename),
                'dst_filename': self.generate_output_filename(sequence_number, 'female', file_number)
            })
            sequence_number += 1
            
            # 8. 间隔（女音频第二次后）
            interval_type, _ = self.interval_manager.get_interval_for_position(sequence_number, custom_strategy)
            processing_plan.append({
                'sequence': sequence_number,
                'type': 'interval',
                'interval_type': interval_type,
                'dst_filename': self.generate_output_filename(sequence_number, None, None, interval_type)
            })
            sequence_number += 1
            
            # 9. 男音频（第二次）
            processing_plan.append({
                'sequence': sequence_number,
                'type': 'audio',
                'audio_type': 'male',
                'file_number': file_number,
                'src_file': os.path.join(self.src_dir, "男音频", filename),
                'dst_filename': self.generate_output_filename(sequence_number, 'male', file_number)
            })
            sequence_number += 1
            
            # 10. 间隔（男音频第二次后，句子结束）
            interval_type, _ = self.interval_manager.get_interval_for_position(sequence_number, custom_strategy)
            processing_plan.append({
                'sequence': sequence_number,
                'type': 'interval',
                'interval_type': interval_type,
                'dst_filename': self.generate_output_filename(sequence_number, None, None, interval_type)
            })
            sequence_number += 1
        
        return processing_plan 