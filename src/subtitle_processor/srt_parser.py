"""
SRT文件解析器

负责解析SRT格式的字幕文件，提取时间轴信息和字幕内容。
"""

import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass


@dataclass
class SubtitleEntry:
    """字幕条目数据类"""
    index: int
    start_time: str
    end_time: str
    content: str
    start_ms: int
    end_ms: int


class SRTParser:
    """SRT文件解析器"""
    
    def __init__(self):
        """初始化解析器"""
        self.time_pattern = re.compile(r'(\d{2}):(\d{2}):(\d{2}),(\d{3})')
    
    def parse_file(self, file_path: str) -> List[SubtitleEntry]:
        """
        解析SRT文件
        
        Args:
            file_path: SRT文件路径
            
        Returns:
            字幕条目列表
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
            return self.parse_content(content)
        except Exception as e:
            raise Exception(f"解析SRT文件失败: {str(e)}")
    
    def parse_content(self, content: str) -> List[SubtitleEntry]:
        """
        解析SRT内容
        
        Args:
            content: SRT文件内容
            
        Returns:
            字幕条目列表
        """
        # 分割字幕条目
        entries = []
        blocks = content.strip().split('\n\n')
        
        for block in blocks:
            if block.strip():
                entry = self._parse_block(block)
                if entry:
                    entries.append(entry)
        
        return entries
    
    def _parse_block(self, block: str) -> Optional[SubtitleEntry]:
        """
        解析单个字幕块
        
        Args:
            block: 字幕块内容
            
        Returns:
            字幕条目，如果解析失败则返回None
        """
        lines = block.strip().split('\n')
        if len(lines) < 3:
            return None
        
        try:
            # 解析序号
            index = int(lines[0].strip())
            
            # 解析时间轴
            time_line = lines[1].strip()
            start_time, end_time = self._parse_time_line(time_line)
            
            # 解析内容
            content = '\n'.join(lines[2:]).strip()
            
            # 转换为毫秒
            start_ms = self._time_to_ms(start_time)
            end_ms = self._time_to_ms(end_time)
            
            return SubtitleEntry(
                index=index,
                start_time=start_time,
                end_time=end_time,
                content=content,
                start_ms=start_ms,
                end_ms=end_ms
            )
        
        except Exception:
            return None
    
    def _parse_time_line(self, time_line: str) -> Tuple[str, str]:
        """
        解析时间轴行
        
        Args:
            time_line: 时间轴字符串，格式如 "00:00:00,000 --> 00:00:01,000"
            
        Returns:
            (开始时间, 结束时间) 的元组
        """
        parts = time_line.split(' --> ')
        if len(parts) != 2:
            raise ValueError(f"无效的时间轴格式: {time_line}")
        
        start_time = parts[0].strip()
        end_time = parts[1].strip()
        
        # 验证时间格式
        if not self._is_valid_time_format(start_time) or not self._is_valid_time_format(end_time):
            raise ValueError(f"无效的时间格式: {time_line}")
        
        return start_time, end_time
    
    def _is_valid_time_format(self, time_str: str) -> bool:
        """
        验证时间格式是否正确
        
        Args:
            time_str: 时间字符串
            
        Returns:
            格式是否正确
        """
        return bool(self.time_pattern.match(time_str))
    
    def _time_to_ms(self, time_str: str) -> int:
        """
        将时间字符串转换为毫秒
        
        Args:
            time_str: 时间字符串，格式如 "00:00:00,000"
            
        Returns:
            毫秒数
        """
        match = self.time_pattern.match(time_str)
        if not match:
            raise ValueError(f"无效的时间格式: {time_str}")
        
        hours, minutes, seconds, milliseconds = map(int, match.groups())
        total_ms = (hours * 3600 + minutes * 60 + seconds) * 1000 + milliseconds
        return total_ms
    
    def ms_to_time(self, ms: int) -> str:
        """
        将毫秒转换为时间字符串
        
        Args:
            ms: 毫秒数
            
        Returns:
            时间字符串，格式如 "00:00:00,000"
        """
        total_seconds = ms // 1000
        milliseconds = ms % 1000
        
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        
        return f"{hours:02d}:{minutes:02d}:{seconds:02d},{milliseconds:03d}"
    
    def filter_entries_by_content(self, entries: List[SubtitleEntry], 
                                 pattern: str) -> List[SubtitleEntry]:
        """
        根据内容模式过滤字幕条目
        
        Args:
            entries: 字幕条目列表
            pattern: 正则表达式模式
            
        Returns:
            过滤后的字幕条目列表
        """
        regex = re.compile(pattern, re.IGNORECASE)
        return [entry for entry in entries if regex.search(entry.content)]
    
    def find_entries_by_time_range(self, entries: List[SubtitleEntry], 
                                  start_ms: int, end_ms: int) -> List[SubtitleEntry]:
        """
        根据时间范围查找字幕条目
        
        Args:
            entries: 字幕条目列表
            start_ms: 开始时间（毫秒）
            end_ms: 结束时间（毫秒）
            
        Returns:
            时间范围内的字幕条目列表
        """
        return [entry for entry in entries 
                if entry.start_ms >= start_ms and entry.end_ms <= end_ms]
    
    def get_entries_by_index_range(self, entries: List[SubtitleEntry], 
                                  start_index: int, end_index: int) -> List[SubtitleEntry]:
        """
        根据序号范围获取字幕条目
        
        Args:
            entries: 字幕条目列表
            start_index: 开始序号
            end_index: 结束序号
            
        Returns:
            序号范围内的字幕条目列表
        """
        return [entry for entry in entries 
                if start_index <= entry.index <= end_index]
    
    def validate_entries(self, entries: List[SubtitleEntry]) -> Dict[str, any]:
        """
        验证字幕条目的有效性
        
        Args:
            entries: 字幕条目列表
            
        Returns:
            验证结果字典
        """
        validation_result = {
            'total_entries': len(entries),
            'valid_entries': 0,
            'invalid_entries': 0,
            'errors': [],
            'warnings': []
        }
        
        for entry in entries:
            try:
                # 检查时间顺序
                if entry.start_ms >= entry.end_ms:
                    validation_result['errors'].append(
                        f"序号 {entry.index}: 开始时间不能大于等于结束时间"
                    )
                    validation_result['invalid_entries'] += 1
                    continue
                
                # 检查内容是否为空
                if not entry.content.strip():
                    validation_result['warnings'].append(
                        f"序号 {entry.index}: 内容为空"
                    )
                
                validation_result['valid_entries'] += 1
                
            except Exception as e:
                validation_result['errors'].append(
                    f"序号 {entry.index}: 验证失败 - {str(e)}"
                )
                validation_result['invalid_entries'] += 1
        
        validation_result['is_valid'] = validation_result['invalid_entries'] == 0
        return validation_result
    
    def export_to_text(self, entries: List[SubtitleEntry], 
                       output_path: str, include_timestamps: bool = True):
        """
        导出字幕条目到文本文件
        
        Args:
            entries: 字幕条目列表
            output_path: 输出文件路径
            include_timestamps: 是否包含时间戳
        """
        try:
            with open(output_path, 'w', encoding='utf-8') as file:
                for entry in entries:
                    if include_timestamps:
                        file.write(f"[{entry.start_time} --> {entry.end_time}] ")
                    file.write(f"{entry.content}\n")
        except Exception as e:
            raise Exception(f"导出文本文件失败: {str(e)}")
    
    def get_statistics(self, entries: List[SubtitleEntry]) -> Dict[str, any]:
        """
        获取字幕文件统计信息
        
        Args:
            entries: 字幕条目列表
            
        Returns:
            统计信息字典
        """
        if not entries:
            return {
                'total_entries': 0,
                'total_duration_ms': 0,
                'total_duration': '00:00:00,000',
                'average_duration_ms': 0,
                'average_duration': '00:00:00,000'
            }
        
        total_duration_ms = sum(entry.end_ms - entry.start_ms for entry in entries)
        average_duration_ms = total_duration_ms // len(entries)
        
        return {
            'total_entries': len(entries),
            'total_duration_ms': total_duration_ms,
            'total_duration': self.ms_to_time(total_duration_ms),
            'average_duration_ms': average_duration_ms,
            'average_duration': self.ms_to_time(average_duration_ms),
            'first_entry_time': entries[0].start_time,
            'last_entry_time': entries[-1].end_time
        } 