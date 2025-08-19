"""
时间轴计算器

实现序号1-173的复杂时间轴逻辑，根据基础时间轴计算
各个序号段的时间点。
"""

from typing import Dict, List, Tuple, Optional
from .srt_parser import SubtitleEntry, SRTParser
import re


class TimeCalculator:
    """时间轴计算器"""
    
    def __init__(self):
        """初始化时间计算器"""
        self.parser = SRTParser()
    
    def calculate_complete_timeline(self, base_srt_path: str, 
                                  content_srt_path: str) -> List[SubtitleEntry]:
        """
        计算完整的时间轴（序号1-173）
        
        新的逻辑：使用完整字幕参考的时间轴作为基础，去除附时间轴文稿的时间轴
        
        Args:
            base_srt_path: 附时间轴文稿.srt 文件路径（仅用于内容参考）
            content_srt_path: 完整字幕参考.srt 文件路径（用于时间轴和基础内容）
            
        Returns:
            完整的字幕条目列表
        """
        # 解析文件
        base_entries = self.parser.parse_file(base_srt_path)
        content_entries = self.parser.parse_file(content_srt_path)
        
        # 验证文件
        if not base_entries or not content_entries:
            raise ValueError("无法解析SRT文件")
        
        # 使用完整字幕参考的时间轴作为基础
        # 序号1-30：显示序号，使用完整字幕参考的时间轴
        timeline_1_30 = self._calculate_timeline_1_30_from_content(content_entries)
        complete_timeline = []
        complete_timeline.extend(timeline_1_30)
        
        # 根据实际句子数量动态生成其他序号段
        actual_sentence_count = len(timeline_1_30)
        
        if actual_sentence_count > 0:
            # 序号31-60：英文内容，使用完整字幕参考的时间轴
            timeline_31_60 = self._calculate_timeline_31_60_from_content(content_entries, actual_sentence_count)
            complete_timeline.extend(timeline_31_60)
            
            # 序号61-90：音标内容，使用完整字幕参考的时间轴
            timeline_61_90 = self._calculate_timeline_61_90_from_content(content_entries, actual_sentence_count)
            complete_timeline.extend(timeline_61_90)
            
            # 序号91-120：中文翻译，使用完整字幕参考的时间轴
            timeline_91_120 = self._calculate_timeline_91_120_from_content(content_entries, actual_sentence_count)
            complete_timeline.extend(timeline_91_120)
            
            # 序号121-150：中英对照，使用完整字幕参考的时间轴
            timeline_121_150 = self._calculate_timeline_121_150_from_content(content_entries, actual_sentence_count)
            complete_timeline.extend(timeline_121_150)
            
            # 序号151-173：中英对照（前13句），使用完整字幕参考的时间轴
            timeline_151_173 = self._calculate_timeline_151_173_from_content(content_entries, actual_sentence_count)
            complete_timeline.extend(timeline_151_173)
        
        # 重新编号
        for i, entry in enumerate(complete_timeline, 1):
            entry.index = i
        
        return complete_timeline
    
    def _calculate_timeline_1_30(self, content_entries: List[SubtitleEntry]) -> List[SubtitleEntry]:
        """
        计算序号1-30的时间轴（显示序号）
        
        Args:
            content_entries: 完整字幕参考的条目
            
        Returns:
            序号1-30的字幕条目
        """
        timeline = []
        
        # 查找序号1-30的条目
        for i in range(1, 31):
            # 查找包含 "i/30" 格式的条目
            target_content = f"{i}/30"
            
            for entry in content_entries:
                if target_content in entry.content:
                    # 创建新的序号条目
                    new_entry = SubtitleEntry(
                        index=i,
                        start_time=entry.start_time,
                        end_time=entry.end_time,
                        content=target_content,
                        start_ms=entry.start_ms,
                        end_ms=entry.end_ms
                    )
                    timeline.append(new_entry)
                    break
        
        return timeline
    
    def _calculate_timeline_31_60(self, base_entries: List[SubtitleEntry], sentence_count: int) -> List[SubtitleEntry]:
        """
        计算序号31-60的时间轴（英文内容）
        
        Args:
            base_entries: 附时间轴文稿的条目
            sentence_count: 实际句子数量
            
        Returns:
            序号31-60的字幕条目
        """
        timeline = []
        current_index = 31
        
        # 按句子分组处理
        sentence_groups = self._group_entries_by_sentence(base_entries)
        
        for sentence_idx, sentence_entries in enumerate(sentence_groups):
            if sentence_idx >= sentence_count:  # 只处理实际句子数量
                break
            
            # 每句话占用1个字幕条（英文内容）
            if len(sentence_entries) >= 1:  # 确保有足够的条目
                # 使用第一个条目作为英文内容
                first_entry = sentence_entries[0]
                timeline.append(SubtitleEntry(
                    index=current_index,
                    start_time=first_entry.start_time,
                    end_time=first_entry.end_time,
                    content=first_entry.content,
                    start_ms=first_entry.start_ms,
                    end_ms=first_entry.end_ms
                ))
                current_index += 1
        
        return timeline
    
    def _calculate_timeline_61_90(self, base_entries: List[SubtitleEntry], sentence_count: int) -> List[SubtitleEntry]:
        """
        计算序号61-90的时间轴（音标内容）
        
        Args:
            base_entries: 附时间轴文稿的条目
            sentence_count: 实际句子数量
            
        Returns:
            序号61-90的字幕条目
        """
        timeline = []
        current_index = 61
        
        # 按句子分组处理
        sentence_groups = self._group_entries_by_sentence(base_entries)
        
        for sentence_idx, sentence_entries in enumerate(sentence_groups):
            if sentence_idx >= sentence_count:  # 只处理实际句子数量
                break
            
            # 音标时间与英文完全相同
            if len(sentence_entries) >= 1:
                # 使用第一个条目作为音标时间
                first_entry = sentence_entries[0]
                
                # 音标内容（这里需要从整理文稿中获取）
                phonetic_content = f"[音标内容-{sentence_idx + 1}]"  # 占位符
                
                timeline.append(SubtitleEntry(
                    index=current_index,
                    start_time=first_entry.start_time,
                    end_time=first_entry.end_time,
                    content=phonetic_content,
                    start_ms=first_entry.start_ms,
                    end_ms=first_entry.end_ms
                ))
                current_index += 1
        
        return timeline
    
    def _calculate_timeline_91_120(self, base_entries: List[SubtitleEntry], sentence_count: int) -> List[SubtitleEntry]:
        """
        计算序号91-120的时间轴（中文翻译）
        
        Args:
            base_entries: 附时间轴文稿的条目
            sentence_count: 实际句子数量
            
        Returns:
            序号91-120的字幕条目
        """
        timeline = []
        current_index = 91
        
        # 按句子分组处理
        sentence_groups = self._group_entries_by_sentence(base_entries)
        
        for sentence_idx, sentence_entries in enumerate(sentence_groups):
            if sentence_idx >= sentence_count:  # 只处理实际句子数量
                break
            
            # 中文时间与英文完全相同
            if len(sentence_entries) >= 1:
                # 使用第一个条目作为中文时间
                first_entry = sentence_entries[0]
                
                # 中文内容（这里需要从整理文稿中获取）
                chinese_content = f"[中文内容-{sentence_idx + 1}]"  # 占位符
                
                timeline.append(SubtitleEntry(
                    index=current_index,
                    start_time=first_entry.start_time,
                    end_time=first_entry.end_time,
                    content=chinese_content,
                    start_ms=first_entry.start_ms,
                    end_ms=first_entry.end_ms
                ))
                current_index += 1
        
        return timeline
    
    def _calculate_timeline_121_150(self, base_entries: List[SubtitleEntry], sentence_count: int) -> List[SubtitleEntry]:
        """
        计算序号121-150的时间轴（中文翻译）
        
        Args:
            base_entries: 附时间轴文稿的条目
            sentence_count: 实际句子数量
            
        Returns:
            序号121-150的字幕条目
        """
        timeline = []
        current_index = 121
        
        # 按句子分组处理
        sentence_groups = self._group_entries_by_sentence(base_entries)
        
        for sentence_idx, sentence_entries in enumerate(sentence_groups):
            if sentence_idx >= sentence_count:  # 只处理实际句子数量
                break
            
            # 中文时间与英文完全相同
            if len(sentence_entries) >= 4:
                # 使用第2次播放时间作为进入点
                second_entry = sentence_entries[1]
                # 使用第3次播放时间作为分隔点
                third_entry = sentence_entries[2]
                
                # 计算中文的开始和结束时间
                start_time = second_entry.start_time
                end_time = third_entry.end_time
                start_ms = second_entry.start_ms
                end_ms = third_entry.end_ms
                
                # 中文内容（这里需要从整理文稿中获取）
                chinese_content = f"[中文内容-{sentence_idx + 1}]"  # 占位符
                
                timeline.append(SubtitleEntry(
                    index=current_index,
                    start_time=start_time,
                    end_time=end_time,
                    content=chinese_content,
                    start_ms=start_ms,
                    end_ms=end_ms
                ))
                current_index += 1
        
        return timeline
    
    def _calculate_timeline_151_173(self, content_entries: List[SubtitleEntry], sentence_count: int) -> List[SubtitleEntry]:
        """
        计算序号151-173的时间轴（中英对照，前13句）
        
        Args:
            content_entries: 完整字幕参考的条目
            sentence_count: 实际句子数量
            
        Returns:
            序号151-173的字幕条目
        """
        timeline = []
        current_index = 151
        
        # 查找中英对照的条目（根据实际句子数量）
        max_sentences = min(sentence_count, 13)  # 最多13句
        for i in range(1, max_sentences + 1):
            # 查找包含中英对照的条目
            target_pattern = f"{i}/30"
            
            for entry in content_entries:
                if target_pattern in entry.content:
                    # 创建新的中英对照条目
                    new_entry = SubtitleEntry(
                        index=current_index,
                        start_time=entry.start_time,
                        end_time=entry.end_time,
                        content=entry.content,
                        start_ms=entry.start_ms,
                        end_ms=entry.end_ms
                    )
                    timeline.append(new_entry)
                    current_index += 1
                    break
        
        return timeline
    
    def _group_entries_by_sentence(self, entries: List[SubtitleEntry]) -> List[List[SubtitleEntry]]:
        """
        将条目按句子分组
        
        Args:
            entries: 字幕条目列表
            
        Returns:
            按句子分组的条目列表
        """
        sentence_groups = []
        current_sentence = []
        current_content = ""
        
        for entry in entries:
            content = entry.content.strip().lower()
            
            # 检查是否是新的英文句子
            if self._is_english_content(content):
                if current_sentence:
                    sentence_groups.append(current_sentence)
                current_sentence = [entry]
                current_content = content
            else:
                # 检查是否是同一句子的重复或翻译
                if self._belongs_to_same_sentence(content, current_content):
                    current_sentence.append(entry)
                else:
                    # 可能是新的句子
                    if current_sentence:
                        sentence_groups.append(current_sentence)
                    current_sentence = [entry]
                    current_content = content
        
        # 添加最后一组
        if current_sentence:
            sentence_groups.append(current_sentence)
        
        return sentence_groups
    
    def _is_english_content(self, content: str) -> bool:
        """
        检查内容是否是英文
        
        Args:
            content: 内容字符串
            
        Returns:
            是否是英文内容
        """
        # 简单的英文检测：包含英文字母且不包含中文字符
        has_english = bool(re.search(r'[a-zA-Z]', content))
        has_chinese = bool(re.search(r'[\u4e00-\u9fff]', content))
        return has_english and not has_chinese
    
    def _belongs_to_same_sentence(self, content: str, base_content: str) -> bool:
        """
        检查内容是否属于同一句子
        
        Args:
            content: 当前内容
            base_content: 基础内容
            
        Returns:
            是否属于同一句子
        """
        # 简单的相似性检测
        # 这里可以根据实际需求实现更复杂的逻辑
        if not base_content:
            return False
        
        # 检查是否是同一句子的重复或翻译
        # 可以通过关键词匹配或相似度计算来判断
        return True  # 简化实现
    
    def calculate_timeline_for_sentence(self, sentence_index: int, 
                                      base_entries: List[SubtitleEntry]) -> Dict[str, any]:
        """
        计算指定句子的时间轴信息
        
        Args:
            sentence_index: 句子索引（0-based）
            base_entries: 基础字幕条目
            
        Returns:
            句子的时间轴信息
        """
        sentence_groups = self._group_entries_by_sentence(base_entries)
        
        if sentence_index >= len(sentence_groups):
            return {}
        
        sentence_entries = sentence_groups[sentence_index]
        
        if len(sentence_entries) < 4:
            return {}
        
        # 提取关键时间点
        first_english = sentence_entries[0]  # 第1次英文
        second_english = sentence_entries[1]  # 第2次英文
        third_english = sentence_entries[2]  # 第3次英文
        chinese = sentence_entries[2]  # 中文（通常是第3个条目）
        
        # 计算下一个句子的开始时间
        next_start_ms = 0
        if sentence_index + 1 < len(sentence_groups):
            next_sentence = sentence_groups[sentence_index + 1]
            if next_sentence:
                next_start_ms = next_sentence[0].start_ms
        
        return {
            'sentence_index': sentence_index,
            'first_english': {
                'start': first_english.start_time,
                'end': first_english.end_time,
                'start_ms': first_english.start_ms,
                'end_ms': first_english.end_ms
            },
            'second_english': {
                'start': second_english.start_time,
                'end': second_english.end_time,
                'start_ms': second_english.start_ms,
                'end_ms': second_english.end_ms
            },
            'third_english': {
                'start': third_english.start_time,
                'end': third_english.end_time,
                'start_ms': third_english.start_ms,
                'end_ms': third_english.end_ms
            },
            'chinese': {
                'start': chinese.start_time,
                'end': chinese.end_time,
                'start_ms': chinese.start_ms,
                'end_ms': chinese.end_ms
            },
            'next_sentence_start_ms': next_start_ms
        }
    
    def validate_timeline_calculation(self, timeline: List[SubtitleEntry]) -> Dict[str, any]:
        """
        验证时间轴计算的正确性
        
        Args:
            timeline: 计算出的时间轴
            
        Returns:
            验证结果
        """
        validation_result = {
            'total_entries': len(timeline),
            'expected_entries': 173,
            'is_complete': len(timeline) == 173,
            'errors': [],
            'warnings': []
        }
        
        # 检查序号连续性
        for i, entry in enumerate(timeline, 1):
            if entry.index != i:
                validation_result['errors'].append(
                    f"序号不连续: 期望 {i}, 实际 {entry.index}"
                )
        
        # 检查时间顺序
        for i in range(len(timeline) - 1):
            current = timeline[i]
            next_entry = timeline[i + 1]
            
            if current.end_ms > next_entry.start_ms:
                validation_result['warnings'].append(
                    f"时间重叠: 序号 {current.index} 结束时间 {current.end_time} "
                    f"大于序号 {next_entry.index} 开始时间 {next_entry.start_time}"
                )
        
        validation_result['is_valid'] = len(validation_result['errors']) == 0
        return validation_result 

    def _calculate_timeline_1_30_from_content(self, content_entries: List[SubtitleEntry]) -> List[SubtitleEntry]:
        """
        从完整字幕参考中计算序号1-30的时间轴（显示序号）
        
        Args:
            content_entries: 完整字幕参考的条目
            
        Returns:
            序号1-30的字幕条目
        """
        timeline = []
        
        # 查找序号1-30的条目
        for i in range(1, 31):
            # 查找包含 "i/30" 格式的条目
            target_content = f"{i}/30"
            
            for entry in content_entries:
                if target_content in entry.content:
                    # 创建新的序号条目，使用完整字幕参考的时间轴
                    new_entry = SubtitleEntry(
                        index=i,
                        start_time=entry.start_time,
                        end_time=entry.end_time,
                        content=target_content,
                        start_ms=entry.start_ms,
                        end_ms=entry.end_ms
                    )
                    timeline.append(new_entry)
                    break
        
        return timeline
    
    def _calculate_timeline_31_60_from_content(self, content_entries: List[SubtitleEntry], sentence_count: int) -> List[SubtitleEntry]:
        """
        从完整字幕参考中计算序号31-60的时间轴（英文内容）
        
        Args:
            content_entries: 完整字幕参考的条目
            sentence_count: 实际句子数量
            
        Returns:
            序号31-60的字幕条目
        """
        timeline = []
        current_index = 31
        
        # 按句子分组处理，使用完整字幕参考的时间轴
        sentence_groups = self._group_entries_by_sentence_from_content(content_entries)
        
        for sentence_idx, sentence_entries in enumerate(sentence_groups):
            if sentence_idx >= sentence_count:  # 只处理实际句子数量
                break
            
            # 每句话占用1个字幕条（英文内容）
            if len(sentence_entries) >= 1:  # 确保有足够的条目
                # 使用第一个条目作为英文内容，保持完整字幕参考的时间轴
                first_entry = sentence_entries[0]
                timeline.append(SubtitleEntry(
                    index=current_index,
                    start_time=first_entry.start_time,
                    end_time=first_entry.end_time,
                    content=first_entry.content,
                    start_ms=first_entry.start_ms,
                    end_ms=first_entry.end_ms
                ))
                current_index += 1
        
        return timeline
    
    def _calculate_timeline_61_90_from_content(self, content_entries: List[SubtitleEntry], sentence_count: int) -> List[SubtitleEntry]:
        """
        从完整字幕参考中计算序号61-90的时间轴（音标内容）
        
        Args:
            content_entries: 完整字幕参考的条目
            sentence_count: 实际句子数量
            
        Returns:
            序号61-90的字幕条目
        """
        timeline = []
        current_index = 61
        
        # 按句子分组处理，使用完整字幕参考的时间轴
        sentence_groups = self._group_entries_by_sentence_from_content(content_entries)
        
        for sentence_idx, sentence_entries in enumerate(sentence_groups):
            if sentence_idx >= sentence_count:  # 只处理实际句子数量
                break
            
            # 音标时间与英文完全相同，使用完整字幕参考的时间轴
            if len(sentence_entries) >= 1:
                # 使用第一个条目作为音标时间
                first_entry = sentence_entries[0]
                
                # 音标内容（这里需要从整理文稿中获取，但时间轴使用完整字幕参考）
                phonetic_content = f"[音标内容-{sentence_idx + 1}]"  # 占位符
                
                timeline.append(SubtitleEntry(
                    index=current_index,
                    start_time=first_entry.start_time,
                    end_time=first_entry.end_time,
                    content=phonetic_content,
                    start_ms=first_entry.start_ms,
                    end_ms=first_entry.end_ms
                ))
                current_index += 1
        
        return timeline
    
    def _calculate_timeline_91_120_from_content(self, content_entries: List[SubtitleEntry], sentence_count: int) -> List[SubtitleEntry]:
        """
        从完整字幕参考中计算序号91-120的时间轴（中文翻译）
        
        Args:
            content_entries: 完整字幕参考的条目
            sentence_count: 实际句子数量
            
        Returns:
            序号91-120的字幕条目
        """
        timeline = []
        current_index = 91
        
        # 按句子分组处理，使用完整字幕参考的时间轴
        sentence_groups = self._group_entries_by_sentence_from_content(content_entries)
        
        for sentence_idx, sentence_entries in enumerate(sentence_groups):
            if sentence_idx >= sentence_count:  # 只处理实际句子数量
                break
            
            # 中文时间与英文完全相同，使用完整字幕参考的时间轴
            if len(sentence_entries) >= 1:
                # 使用第一个条目作为中文时间
                first_entry = sentence_entries[0]
                
                # 中文内容（这里需要从整理文稿中获取，但时间轴使用完整字幕参考）
                chinese_content = f"[中文内容-{sentence_idx + 1}]"  # 占位符
                
                timeline.append(SubtitleEntry(
                    index=current_index,
                    start_time=first_entry.start_time,
                    end_time=first_entry.end_time,
                    content=chinese_content,
                    start_ms=first_entry.start_ms,
                    end_ms=first_entry.end_ms
                ))
                current_index += 1
        
        return timeline
    
    def _group_entries_by_sentence_from_content(self, content_entries: List[SubtitleEntry]) -> List[List[SubtitleEntry]]:
        """
        从完整字幕参考中按句子分组条目
        
        Args:
            content_entries: 完整字幕参考的条目
            
        Returns:
            按句子分组的条目列表
        """
        sentence_groups = []
        current_sentence = []
        
        for entry in content_entries:
            # 检查是否是新的句子开始（包含序号格式如 "1/30"）
            if re.search(r'\d+/30', entry.content):
                if current_sentence:
                    sentence_groups.append(current_sentence)
                current_sentence = [entry]
            else:
                if current_sentence:
                    current_sentence.append(entry)
        
        # 添加最后一个句子
        if current_sentence:
            sentence_groups.append(current_sentence)
        
        return sentence_groups 