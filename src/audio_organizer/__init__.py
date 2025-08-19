"""
AI课件音频整理模块 v4.0

提供音频文件的重新组织和重命名功能，支持4种间隔音频类型
和智能间隔选择算法。
"""

from .core import AudioOrganizer
from .interval_manager import IntervalManager
from .file_processor import FileProcessor

__version__ = "4.0.0"
__all__ = ["AudioOrganizer", "IntervalManager", "FileProcessor"] 