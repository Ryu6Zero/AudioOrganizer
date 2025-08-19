"""
内容合并器

负责将整理文稿的内容与时间轴信息合并，生成完整的字幕内容。
支持英文、音标、中文的对应关系处理。
"""

import re
from typing import Dict, List, Tuple, Optional
from .srt_parser import SubtitleEntry


class ContentMerger:
    """内容合并器"""
    
    def __init__(self):
        """初始化内容合并器"""
        self.content_pattern = re.compile(r'(\d+)/30\s*\n([^\n]+)\s*\n([^\n]+)\s*\n([^\n]+)', re.MULTILINE)
    
    def parse_content_file(self, content_file_path: str) -> List[Dict[str, str]]:
        """
        解析整理文稿文件
        
        Args:
            content_file_path: 整理文稿文件路径
            
        Returns:
            内容条目列表
        """
        try:
            with open(content_file_path, 'r', encoding='utf-8') as file:
                content = file.read()
            return self.parse_content_text(content)
        except Exception as e:
            raise Exception(f"解析整理文稿失败: {str(e)}")
    
    def parse_content_text(self, content_text: str) -> List[Dict[str, str]]:
        """
        解析整理文稿文本内容
        
        Args:
            content_text: 整理文稿文本内容
            
        Returns:
            内容条目列表
        """
        content_entries = []
        
        # 使用正则表达式匹配内容
        matches = self.content_pattern.findall(content_text)
        
        for match in matches:
            sentence_number = int(match[0])
            english = match[1].strip()
            phonetic = match[2].strip()
            chinese = match[3].strip()
            
            content_entries.append({
                'sentence_number': sentence_number,
                'english': english,
                'phonetic': phonetic,
                'chinese': chinese
            })
        
        # 按句子编号排序
        content_entries.sort(key=lambda x: x['sentence_number'])
        
        return content_entries
    
    def merge_content_with_timeline(self, timeline: List[SubtitleEntry], 
                                  content_entries: List[Dict[str, str]]) -> List[SubtitleEntry]:
        """
        将内容与时间轴合并
        
        新的逻辑：去除附时间轴文稿内容，仅对完整字幕参考中的中文英文与音标内容进行修改工作
        例如：模板中序号1对应Good morning早上好；整理文稿中的序号1对应的是How are you你好吗
        则将模板中一切的good morning替换为 how are you，将一切早上好替换为你好吗
        
        Args:
            timeline: 时间轴条目列表（来自完整字幕参考）
            content_entries: 内容条目列表（来自整理文稿）
            
        Returns:
            合并后的字幕条目列表
        """
        merged_timeline = []
        
        # 创建内容映射表，用于替换
        content_mapping = {}
        for entry in content_entries:
            sentence_number = entry['sentence_number']
            content_mapping[sentence_number] = {
                'english': entry['english'],
                'phonetic': entry['phonetic'],
                'chinese': entry['chinese']
            }
        
        for entry in timeline:
            new_entry = SubtitleEntry(
                index=entry.index,
                start_time=entry.start_time,
                end_time=entry.end_time,
                content=entry.content,
                start_ms=entry.start_ms,
                end_ms=entry.end_ms
            )
            
            # 根据序号范围进行内容替换
            if 1 <= entry.index <= 30:
                # 序号1-30：显示序号
                new_entry.content = f"{entry.index}/30"
            
            elif 31 <= entry.index <= 60:
                # 序号31-60：英文内容
                sentence_idx = (entry.index - 31) // 2
                if sentence_idx < len(content_entries):
                    # 使用整理文稿中的英文内容
                    new_entry.content = content_entries[sentence_idx]['english']
            
            elif 61 <= entry.index <= 90:
                # 序号61-90：音标内容
                sentence_idx = (entry.index - 61) // 2
                if sentence_idx < len(content_entries):
                    # 使用整理文稿中的音标内容
                    new_entry.content = content_entries[sentence_idx]['phonetic']
            
            elif 91 <= entry.index <= 120:
                # 序号91-120：中文翻译
                sentence_idx = entry.index - 91
                if sentence_idx < len(content_entries):
                    # 使用整理文稿中的中文内容
                    new_entry.content = content_entries[sentence_idx]['chinese']
            
            elif 121 <= entry.index <= 150:
                # 序号121-150：中英对照
                sentence_idx = entry.index - 121
                if sentence_idx < len(content_entries):
                    english = content_entries[sentence_idx]['english']
                    chinese = content_entries[sentence_idx]['chinese']
                    new_entry.content = f"{english}\n{chinese}"
            
            elif 151 <= entry.index <= 173:
                # 序号151-173：中英对照（前13句）
                sentence_idx = entry.index - 151
                if sentence_idx < len(content_entries) and sentence_idx < 13:
                    english = content_entries[sentence_idx]['english']
                    chinese = content_entries[sentence_idx]['chinese']
                    new_entry.content = f"{english}\n{chinese}"
            
            merged_timeline.append(new_entry)
        
        return merged_timeline
    
    def create_content_mapping(self, content_entries: List[Dict[str, str]]) -> Dict[int, Dict[str, str]]:
        """
        创建内容映射表
        
        Args:
            content_entries: 内容条目列表
            
        Returns:
            内容映射表
        """
        content_mapping = {}
        
        for entry in content_entries:
            sentence_number = entry['sentence_number']
            content_mapping[sentence_number] = {
                'english': entry['english'],
                'phonetic': entry['phonetic'],
                'chinese': entry['chinese']
            }
        
        return content_mapping
    
    def validate_content_merge(self, original_timeline: List[SubtitleEntry], 
                              merged_timeline: List[SubtitleEntry]) -> Dict[str, any]:
        """
        验证内容合并的正确性
        
        Args:
            original_timeline: 原始时间轴
            merged_timeline: 合并后的时间轴
            
        Returns:
            验证结果
        """
        validation_result = {
            'total_entries': len(merged_timeline),
            'content_filled_entries': 0,
            'empty_content_entries': 0,
            'errors': [],
            'warnings': []
        }
        
        for entry in merged_timeline:
            if entry.content and entry.content.strip():
                validation_result['content_filled_entries'] += 1
            else:
                validation_result['empty_content_entries'] += 1
                validation_result['warnings'].append(
                    f"序号 {entry.index}: 内容为空"
                )
        
        # 检查内容填充率
        fill_rate = validation_result['content_filled_entries'] / validation_result['total_entries']
        validation_result['fill_rate'] = fill_rate
        validation_result['is_acceptable'] = fill_rate >= 0.8  # 80%以上内容填充率认为可接受
        
        return validation_result
    
    def export_content_summary(self, content_entries: List[Dict[str, str]], 
                              output_path: str):
        """
        导出内容摘要
        
        Args:
            content_entries: 内容条目列表
            output_path: 输出文件路径
        """
        try:
            with open(output_path, 'w', encoding='utf-8') as file:
                file.write("AI课件内容摘要\n")
                file.write("=" * 50 + "\n\n")
                
                for entry in content_entries:
                    file.write(f"句子 {entry['sentence_number']}/30:\n")
                    file.write(f"英文: {entry['english']}\n")
                    file.write(f"音标: {entry['phonetic']}\n")
                    file.write(f"中文: {entry['chinese']}\n")
                    file.write("-" * 30 + "\n\n")
                
                file.write(f"总计: {len(content_entries)} 个句子\n")
        
        except Exception as e:
            raise Exception(f"导出内容摘要失败: {str(e)}")
    
    def get_content_statistics(self, content_entries: List[Dict[str, str]]) -> Dict[str, any]:
        """
        获取内容统计信息
        
        Args:
            content_entries: 内容条目列表
            
        Returns:
            统计信息
        """
        if not content_entries:
            return {
                'total_sentences': 0,
                'english_words': 0,
                'chinese_chars': 0,
                'average_english_length': 0,
                'average_chinese_length': 0
            }
        
        total_english_words = 0
        total_chinese_chars = 0
        
        for entry in content_entries:
            # 计算英文单词数
            english_words = len(entry['english'].split())
            total_english_words += english_words
            
            # 计算中文字符数
            chinese_chars = len(entry['chinese'])
            total_chinese_chars += chinese_chars
        
        return {
            'total_sentences': len(content_entries),
            'english_words': total_english_words,
            'chinese_chars': total_chinese_chars,
            'average_english_length': total_english_words / len(content_entries),
            'average_chinese_length': total_chinese_chars / len(content_entries)
        }
    
    def find_content_by_pattern(self, content_entries: List[Dict[str, str]], 
                               pattern: str, field: str = 'all') -> List[Dict[str, str]]:
        """
        根据模式查找内容
        
        Args:
            content_entries: 内容条目列表
            pattern: 搜索模式
            field: 搜索字段 ('english', 'phonetic', 'chinese', 'all')
            
        Returns:
            匹配的内容条目列表
        """
        regex = re.compile(pattern, re.IGNORECASE)
        matched_entries = []
        
        for entry in content_entries:
            if field == 'all':
                # 搜索所有字段
                if (regex.search(entry['english']) or 
                    regex.search(entry['phonetic']) or 
                    regex.search(entry['chinese'])):
                    matched_entries.append(entry)
            elif field in entry:
                # 搜索指定字段
                if regex.search(entry[field]):
                    matched_entries.append(entry)
        
        return matched_entries
    
    def replace_content_placeholder(self, timeline: List[SubtitleEntry], 
                                  content_entries: List[Dict[str, str]]) -> List[SubtitleEntry]:
        """
        替换内容占位符
        
        Args:
            timeline: 时间轴条目列表
            content_entries: 内容条目列表
            
        Returns:
            替换后的时间轴条目列表
        """
        updated_timeline = []
        
        for entry in timeline:
            new_entry = SubtitleEntry(
                index=entry.index,
                start_time=entry.start_time,
                end_time=entry.end_time,
                content=entry.content,
                start_ms=entry.start_ms,
                end_ms=entry.end_ms
            )
            
            # 替换占位符
            if '[音标内容-' in entry.content:
                # 提取句子编号
                match = re.search(r'\[音标内容-(\d+)\]', entry.content)
                if match:
                    sentence_num = int(match.group(1))
                    if sentence_num <= len(content_entries):
                        new_entry.content = content_entries[sentence_num - 1]['phonetic']
            
            elif '[中文内容-' in entry.content:
                # 提取句子编号
                match = re.search(r'\[中文内容-(\d+)\]', entry.content)
                if match:
                    sentence_num = int(match.group(1))
                    if sentence_num <= len(content_entries):
                        new_entry.content = content_entries[sentence_num - 1]['chinese']
            
            updated_timeline.append(new_entry)
        
        return updated_timeline 