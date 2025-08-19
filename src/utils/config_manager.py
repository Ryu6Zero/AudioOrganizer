"""
配置管理器

负责管理应用程序的配置信息，包括音频处理配置、字幕处理配置等。
"""

import json
import os
from typing import Dict, Any, Optional
from pathlib import Path


class ConfigManager:
    """配置管理器"""
    
    def __init__(self, config_dir: str = None):
        """
        初始化配置管理器
        
        Args:
            config_dir: 配置目录路径，如果为None则使用默认路径
        """
        if config_dir is None:
            # 使用默认配置目录
            self.config_dir = os.path.join(os.path.expanduser("~"), ".ai_course_tool")
        else:
            self.config_dir = config_dir
        
        # 确保配置目录存在
        os.makedirs(self.config_dir, exist_ok=True)
        
        # 配置文件路径
        self.config_file = os.path.join(self.config_dir, "config.json")
        self.audio_config_file = os.path.join(self.config_dir, "audio_config.json")
        self.subtitle_config_file = os.path.join(self.config_dir, "subtitle_config.json")
        
        # 默认配置
        self.default_config = {
            'version': '4.0.0',
            'language': 'zh_CN',
            'theme': 'default',
            'auto_save': True,
            'backup_enabled': True,
            'max_backup_files': 10
        }
        
        self.default_audio_config = {
            'source_directory': r"D:\AI制作\脚本用音频",
            'output_directory': r"D:\AI制作\输出音频",
            'interval_strategy': {
                'female_first': 'short',
                'male_first': 'short',
                'chinese': 'short',
                'female_second': 'short',
                'male_second': 'long'
            },
            'processing_mode': 'auto',
            'default_count': 30,
            'file_naming_pattern': '{sequence:05d}-{type}({audio_type}).mp3'
        }
        
        self.default_subtitle_config = {
            'input_directory': '',
            'output_directory': '',
            'base_srt_file': '',
            'content_srt_file': '',
            'content_text_file': '',
            'output_format': 'srt',
            'encoding': 'utf-8',
            'include_timestamps': True,
            'auto_numbering': True
        }
        
        # 加载配置
        self.config = self._load_config()
        self.audio_config = self._load_audio_config()
        self.subtitle_config = self._load_subtitle_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """加载主配置"""
        return self._load_json_file(self.config_file, self.default_config)
    
    def _load_audio_config(self) -> Dict[str, Any]:
        """加载音频处理配置"""
        return self._load_json_file(self.audio_config_file, self.default_audio_config)
    
    def _load_subtitle_config(self) -> Dict[str, Any]:
        """加载字幕处理配置"""
        return self._load_json_file(self.subtitle_config_file, self.default_subtitle_config)
    
    def _load_json_file(self, file_path: str, default_config: Dict[str, Any]) -> Dict[str, Any]:
        """加载JSON配置文件"""
        try:
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as file:
                    loaded_config = json.load(file)
                    # 合并默认配置和加载的配置
                    merged_config = {**default_config, **loaded_config}
                    return merged_config
            else:
                # 文件不存在，创建默认配置
                self._save_json_file(file_path, default_config)
                return default_config
        except Exception as e:
            print(f"加载配置文件失败 {file_path}: {str(e)}")
            return default_config
    
    def _save_json_file(self, file_path: str, config: Dict[str, Any]) -> bool:
        """保存JSON配置文件"""
        try:
            with open(file_path, 'w', encoding='utf-8') as file:
                json.dump(config, file, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存配置文件失败 {file_path}: {str(e)}")
            return False
    
    def get_config(self, key: str, default: Any = None) -> Any:
        """
        获取配置值
        
        Args:
            key: 配置键
            default: 默认值
            
        Returns:
            配置值
        """
        return self.config.get(key, default)
    
    def set_config(self, key: str, value: Any) -> bool:
        """
        设置配置值
        
        Args:
            key: 配置键
            value: 配置值
            
        Returns:
            是否设置成功
        """
        self.config[key] = value
        return self._save_json_file(self.config_file, self.config)
    
    def get_audio_config(self, key: str, default: Any = None) -> Any:
        """
        获取音频处理配置值
        
        Args:
            key: 配置键
            default: 默认值
            
        Returns:
            配置值
        """
        return self.audio_config.get(key, default)
    
    def set_audio_config(self, key: str, value: Any) -> bool:
        """
        设置音频处理配置值
        
        Args:
            key: 配置键
            value: 配置值
            
        Returns:
            是否设置成功
        """
        self.audio_config[key] = value
        return self._save_json_file(self.audio_config_file, self.audio_config)
    
    def get_subtitle_config(self, key: str, default: Any = None) -> Any:
        """
        获取字幕处理配置值
        
        Args:
            key: 配置键
            default: 默认值
            
        Returns:
            配置值
        """
        return self.subtitle_config.get(key, default)
    
    def set_subtitle_config(self, key: str, value: Any) -> bool:
        """
        设置字幕处理配置值
        
        Args:
            key: 配置键
            value: 配置值
            
        Returns:
            是否设置成功
        """
        self.subtitle_config[key] = value
        return self._save_json_file(self.subtitle_config_file, self.subtitle_config)
    
    def update_interval_strategy(self, strategy: Dict[str, str]) -> bool:
        """
        更新间隔策略配置
        
        Args:
            strategy: 新的间隔策略
            
        Returns:
            是否更新成功
        """
        current_strategy = self.audio_config.get('interval_strategy', {})
        updated_strategy = {**current_strategy, **strategy}
        return self.set_audio_config('interval_strategy', updated_strategy)
    
    def get_interval_strategy(self) -> Dict[str, str]:
        """获取间隔策略配置"""
        return self.audio_config.get('interval_strategy', {})
    
    def reset_to_defaults(self, config_type: str = 'all') -> bool:
        """
        重置配置为默认值
        
        Args:
            config_type: 配置类型 ('all', 'main', 'audio', 'subtitle')
            
        Returns:
            是否重置成功
        """
        success = True
        
        if config_type in ['all', 'main']:
            success &= self._save_json_file(self.config_file, self.default_config)
            self.config = self.default_config.copy()
        
        if config_type in ['all', 'audio']:
            success &= self._save_json_file(self.audio_config_file, self.default_audio_config)
            self.audio_config = self.default_audio_config.copy()
        
        if config_type in ['all', 'subtitle']:
            success &= self._save_json_file(self.subtitle_config_file, self.default_subtitle_config)
            self.subtitle_config = self.default_subtitle_config.copy()
        
        return success
    
    def export_config(self, output_path: str, config_type: str = 'all') -> bool:
        """
        导出配置到文件
        
        Args:
            output_path: 输出文件路径
            config_type: 配置类型
            
        Returns:
            是否导出成功
        """
        try:
            export_data = {}
            
            if config_type in ['all', 'main']:
                export_data['main_config'] = self.config
            
            if config_type in ['all', 'audio']:
                export_data['audio_config'] = self.audio_config
            
            if config_type in ['all', 'subtitle']:
                export_data['subtitle_config'] = self.subtitle_config
            
            with open(output_path, 'w', encoding='utf-8') as file:
                json.dump(export_data, file, ensure_ascii=False, indent=2)
            
            return True
        
        except Exception as e:
            print(f"导出配置失败: {str(e)}")
            return False
    
    def import_config(self, config_file: str, config_type: str = 'all', 
                      overwrite: bool = False) -> bool:
        """
        从文件导入配置
        
        Args:
            config_file: 配置文件路径
            config_type: 配置类型
            overwrite: 是否覆盖现有配置
            
        Returns:
            是否导入成功
        """
        try:
            with open(config_file, 'r', encoding='utf-8') as file:
                import_data = json.load(file)
            
            success = True
            
            if config_type in ['all', 'main'] and 'main_config' in import_data:
                if overwrite:
                    self.config = import_data['main_config']
                    success &= self._save_json_file(self.config_file, self.config)
                else:
                    # 合并配置
                    merged_config = {**self.config, **import_data['main_config']}
                    self.config = merged_config
                    success &= self._save_json_file(self.config_file, self.config)
            
            if config_type in ['all', 'audio'] and 'audio_config' in import_data:
                if overwrite:
                    self.audio_config = import_data['audio_config']
                    success &= self._save_json_file(self.audio_config_file, self.audio_config)
                else:
                    # 合并配置
                    merged_config = {**self.audio_config, **import_data['audio_config']}
                    self.audio_config = merged_config
                    success &= self._save_json_file(self.audio_config_file, self.audio_config)
            
            if config_type in ['all', 'subtitle'] and 'subtitle_config' in import_data:
                if overwrite:
                    self.subtitle_config = import_data['subtitle_config']
                    success &= self._save_json_file(self.subtitle_config_file, self.subtitle_config)
                else:
                    # 合并配置
                    merged_config = {**self.subtitle_config, **import_data['subtitle_config']}
                    self.subtitle_config = merged_config
                    success &= self._save_json_file(self.subtitle_config_file, self.subtitle_config)
            
            return success
        
        except Exception as e:
            print(f"导入配置失败: {str(e)}")
            return False
    
    def get_config_summary(self) -> Dict[str, Any]:
        """获取配置摘要"""
        return {
            'main_config': {
                'version': self.config.get('version'),
                'language': self.config.get('language'),
                'theme': self.config.get('theme')
            },
            'audio_config': {
                'source_directory': self.audio_config.get('source_directory'),
                'output_directory': self.audio_config.get('output_directory'),
                'processing_mode': self.audio_config.get('processing_mode')
            },
            'subtitle_config': {
                'input_directory': self.subtitle_config.get('input_directory'),
                'output_directory': self.subtitle_config.get('output_directory'),
                'output_format': self.subtitle_config.get('output_format')
            }
        }
    
    def validate_config(self) -> Dict[str, Any]:
        """验证配置的有效性"""
        validation_result = {
            'is_valid': True,
            'errors': [],
            'warnings': []
        }
        
        # 验证音频配置
        source_dir = self.audio_config.get('source_directory', '')
        if not source_dir or not os.path.exists(source_dir):
            validation_result['errors'].append(f"音频源目录不存在: {source_dir}")
            validation_result['is_valid'] = False
        
        output_dir = self.audio_config.get('output_directory', '')
        if not output_dir:
            validation_result['warnings'].append("音频输出目录未设置")
        
        # 验证字幕配置
        subtitle_input_dir = self.subtitle_config.get('input_directory', '')
        if subtitle_input_dir and not os.path.exists(subtitle_input_dir):
            validation_result['warnings'].append(f"字幕输入目录不存在: {subtitle_input_dir}")
        
        subtitle_output_dir = self.subtitle_config.get('output_directory', '')
        if not subtitle_output_dir:
            validation_result['warnings'].append("字幕输出目录未设置")
        
        return validation_result 