"""
文件工具模块

提供文件操作相关的通用功能，包括文件验证、路径处理、备份等。
"""

import os
import shutil
import hashlib
from datetime import datetime
from typing import List, Dict, Tuple, Optional
from pathlib import Path


class FileUtils:
    """文件工具类"""
    
    @staticmethod
    def ensure_directory(path: str) -> bool:
        """
        确保目录存在，如果不存在则创建
        
        Args:
            path: 目录路径
            
        Returns:
            是否成功创建或已存在
        """
        try:
            os.makedirs(path, exist_ok=True)
            return True
        except Exception:
            return False
    
    @staticmethod
    def get_file_info(file_path: str) -> Dict[str, any]:
        """
        获取文件信息
        
        Args:
            file_path: 文件路径
            
        Returns:
            文件信息字典
        """
        try:
            stat = os.stat(file_path)
            return {
                'path': file_path,
                'size': stat.st_size,
                'modified_time': datetime.fromtimestamp(stat.st_mtime),
                'created_time': datetime.fromtimestamp(stat.st_ctime),
                'is_file': os.path.isfile(file_path),
                'is_directory': os.path.isdir(file_path),
                'exists': os.path.exists(file_path)
            }
        except Exception:
            return {
                'path': file_path,
                'exists': False
            }
    
    @staticmethod
    def get_directory_contents(dir_path: str, file_types: List[str] = None) -> Dict[str, List[str]]:
        """
        获取目录内容
        
        Args:
            dir_path: 目录路径
            file_types: 文件类型过滤器，如 ['.mp3', '.srt']
            
        Returns:
            目录内容字典
        """
        if not os.path.exists(dir_path) or not os.path.isdir(dir_path):
            return {'files': [], 'directories': []}
        
        files = []
        directories = []
        
        try:
            for item in os.listdir(dir_path):
                item_path = os.path.join(dir_path, item)
                
                if os.path.isfile(item_path):
                    if file_types is None or any(item.lower().endswith(ft.lower()) for ft in file_types):
                        files.append(item)
                elif os.path.isdir(item_path):
                    directories.append(item)
        except Exception:
            pass
        
        return {
            'files': sorted(files),
            'directories': sorted(directories)
        }
    
    @staticmethod
    def find_files_by_pattern(directory: str, pattern: str, recursive: bool = False) -> List[str]:
        """
        根据模式查找文件
        
        Args:
            directory: 搜索目录
            pattern: 文件名模式（支持通配符）
            recursive: 是否递归搜索子目录
            
        Returns:
            匹配的文件路径列表
        """
        import glob
        
        if recursive:
            pattern = os.path.join(directory, '**', pattern)
        else:
            pattern = os.path.join(directory, pattern)
        
        try:
            return glob.glob(pattern, recursive=recursive)
        except Exception:
            return []
    
    @staticmethod
    def calculate_file_hash(file_path: str, algorithm: str = 'md5') -> Optional[str]:
        """
        计算文件哈希值
        
        Args:
            file_path: 文件路径
            algorithm: 哈希算法 ('md5', 'sha1', 'sha256')
            
        Returns:
            文件哈希值，如果失败则返回None
        """
        if not os.path.exists(file_path):
            return None
        
        try:
            hash_obj = hashlib.new(algorithm)
            with open(file_path, 'rb') as file:
                for chunk in iter(lambda: file.read(4096), b""):
                    hash_obj.update(chunk)
            return hash_obj.hexdigest()
        except Exception:
            return None
    
    @staticmethod
    def backup_file(file_path: str, backup_dir: str = None, suffix: str = None) -> Optional[str]:
        """
        备份文件
        
        Args:
            file_path: 要备份的文件路径
            backup_dir: 备份目录，如果为None则使用原文件所在目录
            suffix: 备份文件后缀，如果为None则使用时间戳
            
        Returns:
            备份文件路径，如果失败则返回None
        """
        if not os.path.exists(file_path):
            return None
        
        try:
            # 确定备份目录
            if backup_dir is None:
                backup_dir = os.path.dirname(file_path)
            
            # 确保备份目录存在
            FileUtils.ensure_directory(backup_dir)
            
            # 生成备份文件名
            filename = os.path.basename(file_path)
            name, ext = os.path.splitext(filename)
            
            if suffix is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                suffix = f"_{timestamp}"
            
            backup_filename = f"{name}{suffix}{ext}"
            backup_path = os.path.join(backup_dir, backup_filename)
            
            # 复制文件
            shutil.copy2(file_path, backup_path)
            
            return backup_path
        
        except Exception:
            return None
    
    @staticmethod
    def create_backup_rotation(file_path: str, backup_dir: str, max_backups: int = 5) -> bool:
        """
        创建轮转备份（保留指定数量的备份文件）
        
        Args:
            file_path: 要备份的文件路径
            backup_dir: 备份目录
            max_backups: 最大备份文件数量
            
        Returns:
            是否备份成功
        """
        try:
            # 创建备份
            backup_path = FileUtils.backup_file(file_path, backup_dir)
            if not backup_path:
                return False
            
            # 获取所有备份文件
            backup_files = []
            for file in os.listdir(backup_dir):
                if file.startswith(os.path.splitext(os.path.basename(file_path))[0]):
                    backup_files.append(os.path.join(backup_dir, file))
            
            # 按修改时间排序
            backup_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
            
            # 删除多余的备份文件
            if len(backup_files) > max_backups:
                for old_backup in backup_files[max_backups:]:
                    try:
                        os.remove(old_backup)
                    except Exception:
                        pass
            
            return True
        
        except Exception:
            return False
    
    @staticmethod
    def safe_copy_file(src: str, dst: str, overwrite: bool = False) -> bool:
        """
        安全复制文件
        
        Args:
            src: 源文件路径
            dst: 目标文件路径
            overwrite: 是否覆盖现有文件
            
        Returns:
            是否复制成功
        """
        try:
            # 检查源文件是否存在
            if not os.path.exists(src):
                return False
            
            # 检查目标文件是否已存在
            if os.path.exists(dst) and not overwrite:
                return False
            
            # 确保目标目录存在
            dst_dir = os.path.dirname(dst)
            if dst_dir:
                FileUtils.ensure_directory(dst_dir)
            
            # 复制文件
            shutil.copy2(src, dst)
            return True
        
        except Exception:
            return False
    
    @staticmethod
    def safe_move_file(src: str, dst: str, overwrite: bool = False) -> bool:
        """
        安全移动文件
        
        Args:
            src: 源文件路径
            dst: 目标文件路径
            overwrite: 是否覆盖现有文件
            
        Returns:
            是否移动成功
        """
        try:
            # 检查源文件是否存在
            if not os.path.exists(src):
                return False
            
            # 检查目标文件是否已存在
            if os.path.exists(dst) and not overwrite:
                return False
            
            # 确保目标目录存在
            dst_dir = os.path.dirname(dst)
            if dst_dir:
                FileUtils.ensure_directory(dst_dir)
            
            # 移动文件
            shutil.move(src, dst)
            return True
        
        except Exception:
            return False
    
    @staticmethod
    def get_file_size_formatted(file_path: str) -> str:
        """
        获取格式化的文件大小
        
        Args:
            file_path: 文件路径
            
        Returns:
            格式化的文件大小字符串
        """
        try:
            size_bytes = os.path.getsize(file_path)
            return FileUtils._format_bytes(size_bytes)
        except Exception:
            return "0 B"
    
    @staticmethod
    def _format_bytes(bytes_value: int) -> str:
        """格式化字节数"""
        if bytes_value == 0:
            return "0 B"
        
        size_names = ["B", "KB", "MB", "GB", "TB"]
        i = 0
        while bytes_value >= 1024 and i < len(size_names) - 1:
            bytes_value /= 1024.0
            i += 1
        
        return f"{bytes_value:.1f} {size_names[i]}"
    
    @staticmethod
    def validate_file_path(file_path: str) -> Dict[str, any]:
        """
        验证文件路径
        
        Args:
            file_path: 文件路径
            
        Returns:
            验证结果
        """
        result = {
            'is_valid': False,
            'exists': False,
            'is_file': False,
            'is_directory': False,
            'is_readable': False,
            'is_writable': False,
            'errors': []
        }
        
        try:
            if os.path.exists(file_path):
                result['exists'] = True
                result['is_file'] = os.path.isfile(file_path)
                result['is_directory'] = os.path.isdir(file_path)
                
                # 检查读写权限
                if os.access(file_path, os.R_OK):
                    result['is_readable'] = True
                
                if os.access(file_path, os.W_OK):
                    result['is_writable'] = True
                
                result['is_valid'] = True
            else:
                result['errors'].append("文件或目录不存在")
                
                # 检查父目录是否存在
                parent_dir = os.path.dirname(file_path)
                if parent_dir and not os.path.exists(parent_dir):
                    result['errors'].append("父目录不存在")
        
        except Exception as e:
            result['errors'].append(f"验证失败: {str(e)}")
        
        return result
    
    @staticmethod
    def get_relative_path(file_path: str, base_path: str) -> str:
        """
        获取相对路径
        
        Args:
            file_path: 文件路径
            base_path: 基础路径
            
        Returns:
            相对路径
        """
        try:
            return os.path.relpath(file_path, base_path)
        except Exception:
            return file_path
    
    @staticmethod
    def normalize_path(path: str) -> str:
        """
        标准化路径
        
        Args:
            path: 路径字符串
            
        Returns:
            标准化后的路径
        """
        try:
            return os.path.normpath(os.path.expanduser(path))
        except Exception:
            return path
    
    @staticmethod
    def is_safe_path(path: str, base_path: str = None) -> bool:
        """
        检查路径是否安全（防止路径遍历攻击）
        
        Args:
            path: 要检查的路径
            base_path: 基础路径，如果指定则检查是否在基础路径内
            
        Returns:
            路径是否安全
        """
        try:
            # 标准化路径
            normalized_path = os.path.normpath(path)
            
            # 检查是否包含危险字符
            dangerous_chars = ['..', '~', '*', '?', '<', '>', '|']
            for char in dangerous_chars:
                if char in normalized_path:
                    return False
            
            # 如果指定了基础路径，检查是否在基础路径内
            if base_path:
                base_path = os.path.normpath(base_path)
                normalized_path = os.path.abspath(normalized_path)
                return normalized_path.startswith(base_path)
            
            return True
        
        except Exception:
            return False 