"""
音频整理核心模块

整合间隔管理器和文件处理器，提供完整的音频整理功能。
支持4种间隔类型和智能间隔选择。
"""

import os
import threading
from typing import Dict, List, Optional, Callable
from .interval_manager import IntervalManager
from .file_processor import FileProcessor


class AudioOrganizer:
    """音频整理器核心类"""
    
    def __init__(self, src_dir: str, dst_dir: str):
        """
        初始化音频整理器
        
        Args:
            src_dir: 源文件夹路径
            dst_dir: 目标文件夹路径
        """
        self.src_dir = src_dir
        self.dst_dir = dst_dir
        self.file_processor = FileProcessor(src_dir, dst_dir)
        self.interval_manager = self.file_processor.interval_manager
        
        # 处理状态
        self.is_processing = False
        self.progress_callback = None
        self.status_callback = None
        
        # 处理配置
        self.processing_mode = "auto"  # "auto" 或 "fixed"
        self.fixed_count = 30
        self.custom_interval_strategy = None
    
    def set_callbacks(self, progress_callback: Callable[[int], None], 
                     status_callback: Callable[[str], None]):
        """
        设置回调函数
        
        Args:
            progress_callback: 进度回调函数
            status_callback: 状态回调函数
        """
        self.progress_callback = progress_callback
        self.status_callback = status_callback
    
    def set_processing_mode(self, mode: str, count: Optional[int] = None):
        """
        设置处理模式
        
        Args:
            mode: 处理模式 ("auto" 或 "fixed")
            count: 固定数量模式下的处理数量
        """
        self.processing_mode = mode
        if mode == "fixed" and count is not None:
            self.fixed_count = count
    
    def set_custom_interval_strategy(self, strategy: Dict):
        """
        设置自定义间隔策略
        
        Args:
            strategy: 自定义策略字典
        """
        self.custom_interval_strategy = strategy
    
    def validate_environment(self) -> Dict[str, any]:
        """
        验证处理环境
        
        Returns:
            验证结果字典
        """
        validation_result = {
            'source_structure': self.file_processor.validate_source_structure(),
            'missing_folders': self.file_processor.get_missing_folders(),
            'interval_files': self.interval_manager.validate_interval_files(),
            'missing_intervals': self.interval_manager.get_missing_intervals(),
            'interval_config': self.interval_manager.create_interval_config()
        }
        
        # 检查是否有足够的间隔文件
        if len(validation_result['missing_intervals']) > 0:
            validation_result['can_process'] = False
            validation_result['error_message'] = f"缺少间隔文件: {', '.join(validation_result['missing_intervals'])}"
        elif len(validation_result['missing_folders']) > 0:
            validation_result['can_process'] = False
            validation_result['error_message'] = f"缺少必要文件夹: {', '.join(validation_result['missing_folders'])}"
        else:
            validation_result['can_process'] = True
            validation_result['error_message'] = None
        
        return validation_result
    
    def get_processing_info(self) -> Dict[str, any]:
        """
        获取处理信息
        
        Returns:
            处理信息字典
        """
        if self.processing_mode == "auto":
            max_number = self.file_processor.get_max_file_number()
            if max_number == 0:
                return {
                    'mode': 'auto',
                    'file_count': 0,
                    'total_output_files': 0,
                    'message': '未找到有效的音频文件'
                }
            
            file_numbers = self.file_processor.get_file_numbers_range(1, max_number)
            total_output_files = len(file_numbers) * 11
            
            return {
                'mode': 'auto',
                'file_count': max_number,
                'file_range': f"0001-{max_number:04d}",
                'total_output_files': total_output_files,
                'message': f"将处理 {max_number} 个文件，生成 {total_output_files} 个输出文件"
            }
        else:
            file_numbers = self.file_processor.get_file_numbers_range(1, self.fixed_count)
            total_output_files = len(file_numbers) * 11
            
            return {
                'mode': 'fixed',
                'file_count': self.fixed_count,
                'file_range': f"0001-{self.fixed_count:04d}",
                'total_output_files': total_output_files,
                'message': f"将处理 {self.fixed_count} 个文件，生成 {total_output_files} 个输出文件"
            }
    
    def start_processing(self) -> bool:
        """
        开始处理音频文件
        
        Returns:
            是否成功启动
        """
        if self.is_processing:
            return False
        
        # 验证环境
        validation = self.validate_environment()
        if not validation['can_process']:
            if self.status_callback:
                self.status_callback(f"❌ {validation['error_message']}")
            return False
        
        # 获取处理信息
        processing_info = self.get_processing_info()
        if processing_info['file_count'] == 0:
            if self.status_callback:
                self.status_callback("❌ 没有找到可处理的文件")
            return False
        
        # 创建输出目录
        if not self.file_processor.create_output_directory():
            if self.status_callback:
                self.status_callback("❌ 无法创建输出目录")
            return False
        
        # 启动处理线程
        self.is_processing = True
        processing_thread = threading.Thread(target=self._process_audio_files, daemon=True)
        processing_thread.start()
        
        return True
    
    def _process_audio_files(self):
        """处理音频文件的内部方法"""
        try:
            # 获取要处理的文件编号
            if self.processing_mode == "auto":
                max_number = self.file_processor.get_max_file_number()
                file_numbers = self.file_processor.get_file_numbers_range(1, max_number)
            else:
                file_numbers = self.file_processor.get_file_numbers_range(1, self.fixed_count)
            
            # 生成处理计划
            processing_plan = self.file_processor.get_processing_plan(file_numbers, self.custom_interval_strategy)
            total_items = len(processing_plan)
            
            if self.status_callback:
                self.status_callback(f"✓ 开始处理 {len(file_numbers)} 个音频文件")
                self.status_callback(f"✓ 将生成 {total_items} 个输出文件")
            
            # 执行处理计划
            processed_count = 0
            success_count = 0
            
            for item in processing_plan:
                if not self.is_processing:  # 检查是否被中断
                    break
                
                try:
                    if item['type'] == 'audio':
                        # 处理音频文件
                        if os.path.exists(item['src_file']):
                            success = self.file_processor.copy_audio_file(
                                item['src_file'], item['dst_filename']
                            )
                            if success:
                                success_count += 1
                                if self.status_callback:
                                    self.status_callback(f"✓ {item['dst_filename']}")
                            else:
                                if self.status_callback:
                                    self.status_callback(f"❌ 复制失败: {item['dst_filename']}")
                        else:
                            if self.status_callback:
                                self.status_callback(f"⚠ 跳过: {item['dst_filename']} (源文件不存在)")
                    
                    elif item['type'] == 'interval':
                        # 处理间隔文件
                        success = self.file_processor.copy_interval_file(
                            item['interval_type'], item['dst_filename']
                        )
                        if success:
                            success_count += 1
                            if self.status_callback:
                                self.status_callback(f"✓ {item['dst_filename']}")
                        else:
                            if self.status_callback:
                                self.status_callback(f"❌ 间隔文件复制失败: {item['dst_filename']}")
                    
                    processed_count += 1
                    
                    # 更新进度
                    if self.progress_callback:
                        progress = int((processed_count / total_items) * 100)
                        self.progress_callback(progress)
                    
                except Exception as e:
                    if self.status_callback:
                        self.status_callback(f"❌ 处理失败: {str(e)}")
            
            # 处理完成
            if self.status_callback:
                self.status_callback(f"\n🎉 处理完成！")
                self.status_callback(f"📊 总计: {total_items} 个文件")
                self.status_callback(f"✅ 成功: {success_count} 个")
                self.status_callback(f"❌ 失败: {total_items - success_count} 个")
                self.status_callback(f"📁 结果保存在: {self.dst_dir}")
            
            # 自动打开输出文件夹
            try:
                os.startfile(self.dst_dir)
            except:
                if self.status_callback:
                    self.status_callback("⚠ 无法自动打开文件夹，请手动查看")
        
        except Exception as e:
            if self.status_callback:
                self.status_callback(f"❌ 处理过程中出错: {str(e)}")
        
        finally:
            self.is_processing = False
            if self.progress_callback:
                self.progress_callback(0)
    
    def stop_processing(self):
        """停止处理"""
        self.is_processing = False
        if self.status_callback:
            self.status_callback("⏹️ 处理已停止")
    
    def get_interval_config(self) -> Dict:
        """获取间隔配置信息"""
        return self.interval_manager.create_interval_config()
    
    def get_available_interval_types(self) -> List[str]:
        """获取可用的间隔类型"""
        return self.interval_manager.get_available_types()
    
    def is_processing_active(self) -> bool:
        """检查是否正在处理"""
        return self.is_processing 