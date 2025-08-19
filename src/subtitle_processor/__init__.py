"""
AI课件字幕处理模块 v4.0

提供SRT文件解析、时间轴处理、多语言内容合并和字幕生成功能。
支持复杂的序号1-173时间轴逻辑。
"""

from .srt_parser import SRTParser
from .time_calculator import TimeCalculator
from .content_merger import ContentMerger
from .srt_generator import SRTGenerator

__version__ = "4.0.0"
__all__ = ["SRTParser", "TimeCalculator", "ContentMerger", "SRTGenerator"] 