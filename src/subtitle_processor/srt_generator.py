"""
SRT文件生成器

负责生成标准SRT格式的字幕文件，支持批量处理和格式验证。
"""

import os
from typing import List, Dict, Optional
from .srt_parser import SubtitleEntry


class SRTGenerator:
    """SRT文件生成器"""
    
    def __init__(self):
        """初始化SRT生成器"""
        self.encoding = 'utf-8'
        self.line_ending = '\n'
    
    def generate_srt_content(self, entries: List[SubtitleEntry]) -> str:
        """
        生成SRT格式的内容
        
        Args:
            entries: 字幕条目列表
            
        Returns:
            SRT格式的字符串内容
        """
        srt_content = ""
        
        for i, entry in enumerate(entries, 1):
            # 序号
            srt_content += f"{i}{self.line_ending}"
            
            # 时间轴
            srt_content += f"{entry.start_time} --> {entry.end_time}{self.line_ending}"
            
            # 内容
            srt_content += f"{entry.content}{self.line_ending}"
            
            # 空行分隔
            if i < len(entries):
                srt_content += self.line_ending
        
        return srt_content
    
    def save_srt_file(self, entries: List[SubtitleEntry], output_path: str, 
                      encoding: Optional[str] = None) -> bool:
        """
        保存SRT文件
        
        Args:
            entries: 字幕条目列表
            output_path: 输出文件路径
            encoding: 文件编码，如果为None则使用默认编码
            
        Returns:
            是否保存成功
        """
        try:
            # 确保输出目录存在
            output_dir = os.path.dirname(output_path)
            if output_dir and not os.path.exists(output_dir):
                os.makedirs(output_dir, exist_ok=True)
            
            # 生成SRT内容
            srt_content = self.generate_srt_content(entries)
            
            # 选择编码
            file_encoding = encoding or self.encoding
            
            # 写入文件
            with open(output_path, 'w', encoding=file_encoding) as file:
                file.write(srt_content)
            
            return True
        
        except Exception as e:
            print(f"保存SRT文件失败: {str(e)}")
            return False
    
    def generate_srt_with_custom_format(self, entries: List[SubtitleEntry], 
                                       format_options: Dict) -> str:
        """
        使用自定义格式生成SRT内容
        
        Args:
            entries: 字幕条目列表
            format_options: 格式选项
            
        Returns:
            自定义格式的SRT内容
        """
        # 默认格式选项
        default_options = {
            'include_index': True,
            'index_start': 1,
            'time_format': 'standard',  # 'standard', 'ms', 'seconds'
            'content_format': 'plain',  # 'plain', 'html', 'markdown'
            'separator': '\n\n'
        }
        
        # 合并用户选项
        options = {**default_options, **format_options}
        
        srt_content = ""
        
        for i, entry in enumerate(entries, options['index_start']):
            # 序号
            if options['include_index']:
                srt_content += f"{i}{self.line_ending}"
            
            # 时间轴
            start_time = self._format_time(entry.start_time, options['time_format'])
            end_time = self._format_time(entry.end_time, options['time_format'])
            srt_content += f"{start_time} --> {end_time}{self.line_ending}"
            
            # 内容
            content = self._format_content(entry.content, options['content_format'])
            srt_content += f"{content}{self.line_ending}"
            
            # 分隔符
            if i < len(entries) + options['index_start'] - 1:
                srt_content += options['separator']
        
        return srt_content
    
    def _format_time(self, time_str: str, format_type: str) -> str:
        """
        格式化时间字符串
        
        Args:
            time_str: 时间字符串
            format_type: 格式类型
            
        Returns:
            格式化后的时间字符串
        """
        if format_type == 'standard':
            return time_str
        elif format_type == 'ms':
            # 转换为毫秒格式
            return self._time_to_ms_str(time_str)
        elif format_type == 'seconds':
            # 转换为秒格式
            return self._time_to_seconds_str(time_str)
        else:
            return time_str
    
    def _time_to_ms_str(self, time_str: str) -> str:
        """将时间字符串转换为毫秒格式"""
        try:
            # 解析时间字符串 "HH:MM:SS,mmm"
            parts = time_str.split(':')
            hours = int(parts[0])
            minutes = int(parts[1])
            seconds_parts = parts[2].split(',')
            seconds = int(seconds_parts[0])
            milliseconds = int(seconds_parts[1])
            
            total_ms = (hours * 3600 + minutes * 60 + seconds) * 1000 + milliseconds
            return str(total_ms)
        except:
            return time_str
    
    def _time_to_seconds_str(self, time_str: str) -> str:
        """将时间字符串转换为秒格式"""
        try:
            # 解析时间字符串 "HH:MM:SS,mmm"
            parts = time_str.split(':')
            hours = int(parts[0])
            minutes = int(parts[1])
            seconds_parts = parts[2].split(',')
            seconds = int(seconds_parts[0])
            milliseconds = int(seconds_parts[1])
            
            total_seconds = hours * 3600 + minutes * 60 + seconds + milliseconds / 1000
            return f"{total_seconds:.3f}"
        except:
            return time_str
    
    def _format_content(self, content: str, format_type: str) -> str:
        """
        格式化内容
        
        Args:
            content: 原始内容
            format_type: 格式类型
            
        Returns:
            格式化后的内容
        """
        if format_type == 'plain':
            return content
        elif format_type == 'html':
            # 转换为HTML格式
            return self._content_to_html(content)
        elif format_type == 'markdown':
            # 转换为Markdown格式
            return self._content_to_markdown(content)
        else:
            return content
    
    def _content_to_html(self, content: str) -> str:
        """将内容转换为HTML格式"""
        # 简单的HTML转换
        html_content = content.replace('\n', '<br>')
        return f"<p>{html_content}</p>"
    
    def _content_to_markdown(self, content: str) -> str:
        """将内容转换为Markdown格式"""
        # 简单的Markdown转换
        return content
    
    def batch_generate_srt(self, entries_list: List[List[SubtitleEntry]], 
                           output_dir: str, filename_pattern: str = "subtitle_{index}.srt") -> List[str]:
        """
        批量生成SRT文件
        
        Args:
            entries_list: 字幕条目列表的列表
            output_dir: 输出目录
            filename_pattern: 文件名模式，{index} 将被替换为索引
            
        Returns:
            生成的文件路径列表
        """
        generated_files = []
        
        for i, entries in enumerate(entries_list):
            # 生成文件名
            filename = filename_pattern.format(index=i + 1)
            output_path = os.path.join(output_dir, filename)
            
            # 生成SRT文件
            if self.save_srt_file(entries, output_path):
                generated_files.append(output_path)
        
        return generated_files
    
    def validate_srt_format(self, srt_content: str) -> Dict[str, any]:
        """
        验证SRT格式的正确性
        
        Args:
            srt_content: SRT内容字符串
            
        Returns:
            验证结果
        """
        validation_result = {
            'is_valid': True,
            'total_blocks': 0,
            'errors': [],
            'warnings': []
        }
        
        # 分割字幕块
        blocks = srt_content.strip().split('\n\n')
        validation_result['total_blocks'] = len(blocks)
        
        for block_idx, block in enumerate(blocks):
            if not block.strip():
                continue
            
            lines = block.strip().split('\n')
            
            # 检查块结构
            if len(lines) < 3:
                validation_result['errors'].append(
                    f"块 {block_idx + 1}: 结构不完整，至少需要3行"
                )
                validation_result['is_valid'] = False
                continue
            
            # 检查序号
            try:
                index = int(lines[0].strip())
                if index != block_idx + 1:
                    validation_result['warnings'].append(
                        f"块 {block_idx + 1}: 序号不连续，期望 {block_idx + 1}，实际 {index}"
                    )
            except ValueError:
                validation_result['errors'].append(
                    f"块 {block_idx + 1}: 序号格式无效"
                )
                validation_result['is_valid'] = False
            
            # 检查时间轴格式
            if len(lines) >= 2:
                time_line = lines[1].strip()
                if ' --> ' not in time_line:
                    validation_result['errors'].append(
                        f"块 {block_idx + 1}: 时间轴格式无效"
                    )
                    validation_result['is_valid'] = False
            
            # 检查内容
            if len(lines) >= 3:
                content = lines[2].strip()
                if not content:
                    validation_result['warnings'].append(
                        f"块 {block_idx + 1}: 内容为空"
                    )
        
        return validation_result
    
    def merge_multiple_srt_files(self, srt_files: List[str], output_path: str) -> bool:
        """
        合并多个SRT文件
        
        Args:
            srt_files: SRT文件路径列表
            output_path: 输出文件路径
            
        Returns:
            是否合并成功
        """
        try:
            all_entries = []
            current_index = 1
            
            for srt_file in srt_files:
                if not os.path.exists(srt_file):
                    continue
                
                # 解析SRT文件
                from .srt_parser import SRTParser
                parser = SRTParser()
                entries = parser.parse_file(srt_file)
                
                # 重新编号并添加到总列表
                for entry in entries:
                    entry.index = current_index
                    all_entries.append(entry)
                    current_index += 1
            
            # 生成合并后的SRT文件
            return self.save_srt_file(all_entries, output_path)
        
        except Exception as e:
            print(f"合并SRT文件失败: {str(e)}")
            return False
    
    def split_srt_file(self, entries: List[SubtitleEntry], 
                       split_points: List[int], output_dir: str, 
                       filename_pattern: str = "part_{index}.srt") -> List[str]:
        """
        分割SRT文件
        
        Args:
            entries: 字幕条目列表
            split_points: 分割点列表（序号）
            output_dir: 输出目录
            filename_pattern: 文件名模式
            
        Returns:
            生成的文件路径列表
        """
        generated_files = []
        
        # 添加开始和结束点
        split_points = [0] + sorted(split_points) + [len(entries)]
        
        for i in range(len(split_points) - 1):
            start_idx = split_points[i]
            end_idx = split_points[i + 1]
            
            # 提取子列表
            sub_entries = entries[start_idx:end_idx]
            
            if sub_entries:
                # 重新编号
                for j, entry in enumerate(sub_entries, 1):
                    entry.index = j
                
                # 生成文件名
                filename = filename_pattern.format(index=i + 1)
                output_path = os.path.join(output_dir, filename)
                
                # 保存文件
                if self.save_srt_file(sub_entries, output_path):
                    generated_files.append(output_path)
        
        return generated_files
    
    def get_srt_statistics(self, entries: List[SubtitleEntry]) -> Dict[str, any]:
        """
        获取SRT文件统计信息
        
        Args:
            entries: 字幕条目列表
            
        Returns:
            统计信息
        """
        if not entries:
            return {
                'total_entries': 0,
                'total_duration_ms': 0,
                'average_duration_ms': 0,
                'longest_entry': None,
                'shortest_entry': None
            }
        
        total_duration_ms = 0
        durations = []
        
        for entry in entries:
            duration = entry.end_ms - entry.start_ms
            total_duration_ms += duration
            durations.append(duration)
        
        # 找到最长和最短的条目
        max_duration_idx = durations.index(max(durations))
        min_duration_idx = durations.index(min(durations))
        
        return {
            'total_entries': len(entries),
            'total_duration_ms': total_duration_ms,
            'average_duration_ms': total_duration_ms / len(entries),
            'longest_entry': {
                'index': entries[max_duration_idx].index,
                'duration_ms': max(durations),
                'content': entries[max_duration_idx].content[:50] + "..." if len(entries[max_duration_idx].content) > 50 else entries[max_duration_idx].content
            },
            'shortest_entry': {
                'index': entries[min_duration_idx].index,
                'duration_ms': min(durations),
                'content': entries[min_duration_idx].content[:50] + "..." if len(entries[min_duration_idx].content) > 50 else entries[min_duration_idx].content
            }
        } 