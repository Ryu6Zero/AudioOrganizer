"""
间隔音频管理系统

管理4种不同类型的间隔音频，并提供智能选择算法
根据播放位置和上下文自动选择合适的间隔类型。
"""

import os
from typing import Dict, List, Optional, Tuple


class IntervalManager:
    """间隔音频管理器"""
    
    def __init__(self, interval_dir: str):
        """
        初始化间隔管理器
        
        Args:
            interval_dir: 间隔音频文件夹路径
        """
        self.interval_dir = interval_dir
        self.interval_types = {
            'none': '无间隔',  # 无间隔选项，不依赖文件
            'short': '短间隔.mp3',
            'medium': '中间隔.mp3',
            'long': '长间隔.mp3'
        }
        self.available_intervals = self._scan_available_intervals()
    
    def _scan_available_intervals(self) -> Dict[str, str]:
        """扫描可用的间隔音频文件"""
        available = {}
        for interval_type, filename in self.interval_types.items():
            if interval_type == 'none':
                # 无间隔选项不需要文件
                available[interval_type] = 'none'
            else:
                file_path = os.path.join(self.interval_dir, filename)
                if os.path.exists(file_path):
                    available[interval_type] = file_path
        return available
    
    def get_available_types(self) -> List[str]:
        """获取可用的间隔类型"""
        return list(self.available_intervals.keys())
    
    def get_interval_file(self, interval_type: str) -> Optional[str]:
        """
        获取指定类型的间隔音频文件路径
        
        Args:
            interval_type: 间隔类型 ('none', 'short', 'medium', 'long')
            
        Returns:
            文件路径，如果不存在则返回None
        """
        if interval_type == 'none':
            return None  # 无间隔不需要文件
        return self.available_intervals.get(interval_type)
    
    def select_interval(self, position: int, context: str, 
                       custom_strategy: Optional[Dict] = None) -> str:
        """
        根据播放位置和上下文智能选择间隔类型
        
        Args:
            position: 在播放序列中的位置 (1-based)
            context: 播放上下文 ('female', 'male', 'chinese')
            custom_strategy: 用户自定义策略
            
        Returns:
            选择的间隔类型
        """
        # 默认策略
        default_strategy = {
            'female_first': 'short',      # 女音频第一次播放后
            'male_first': 'short',        # 男音频第一次播放后
            'chinese': 'short',           # 中音频播放后
            'female_second': 'short',     # 女音频第二次播放后
            'male_second': 'long',        # 男音频第二次播放后（句子结束）
            'sentence_end': 'long'        # 句子完全结束
        }
        
        # 使用用户自定义策略覆盖默认策略
        if custom_strategy:
            default_strategy.update(custom_strategy)
            # 调试信息
            print(f"应用自定义策略: {custom_strategy}")
            print(f"最终策略: {default_strategy}")
        
        # 根据位置和上下文选择间隔
        if context == 'female_first':
            return default_strategy['female_first']
        elif context == 'male_first':
            return default_strategy['male_first']
        elif context == 'chinese':
            return default_strategy['chinese']
        elif context == 'female_second':
            return default_strategy['female_second']
        elif context == 'male_second':
            return default_strategy['male_second']
        else:
            # 对于unknown上下文，检查是否有对应的自定义策略
            # 根据位置推断可能的上下文类型
            sentence_position = ((position - 1) % 11) + 1
            
            if sentence_position == 1:  # 女音频位置
                # 检查是否有female_first的策略
                if 'female_first' in default_strategy:
                    return default_strategy['female_first']
            elif sentence_position == 3:  # 男音频位置
                # 检查是否有male_first的策略
                if 'male_first' in default_strategy:
                    return default_strategy['male_first']
            elif sentence_position == 5:  # 中音频位置
                # 检查是否有chinese的策略
                if 'chinese' in default_strategy:
                    return default_strategy['chinese']
            elif sentence_position == 7:  # 女音频第二次位置
                # 检查是否有female_second的策略
                if 'female_second' in default_strategy:
                    return default_strategy['female_second']
            elif sentence_position == 9:  # 男音频第二次位置
                # 检查是否有male_second的策略
                if 'male_second' in default_strategy:
                    return default_strategy['male_second']
            
            # 如果没有找到对应策略，使用默认的短间隔
            return 'short'
    
    def get_interval_for_position(self, sequence_position: int, custom_strategy: Optional[Dict] = None) -> Tuple[str, str]:
        """
        根据序列位置获取间隔类型和文件路径
        
        Args:
            sequence_position: 在完整序列中的位置
            custom_strategy: 用户自定义间隔策略
            
        Returns:
            (间隔类型, 文件路径) 的元组
        """
        # 计算在句子中的相对位置 (1-11)
        sentence_position = ((sequence_position - 1) % 11) + 1
        
        # 根据位置确定上下文
        # 注意：只有偶数位置才是间隔，奇数位置是音频文件
        if sentence_position == 2:  # 女音频后
            context = 'female_first'
        elif sentence_position == 4:  # 男音频后
            context = 'male_first'
        elif sentence_position == 6:  # 中音频后
            context = 'chinese'
        elif sentence_position == 8:  # 女音频第二次后
            context = 'female_second'
        elif sentence_position == 10:  # 男音频第二次后（句子结束）
            context = 'male_second'
        else:
            # 奇数位置不是间隔，返回默认值
            context = 'unknown'
        
        # 选择间隔类型，使用自定义策略
        interval_type = self.select_interval(sequence_position, context, custom_strategy)
        
        # 调试信息
        print(f"位置 {sequence_position} (句子位置 {sentence_position}): 上下文={context}, 选择间隔={interval_type}")
        
        # 获取文件路径
        file_path = self.get_interval_file(interval_type)
        
        return interval_type, file_path
    
    def validate_interval_files(self) -> Dict[str, bool]:
        """验证所有间隔音频文件是否存在"""
        validation_result = {}
        for interval_type, filename in self.interval_types.items():
            if interval_type == 'none':
                # 无间隔选项不需要文件，始终视为有效
                validation_result[interval_type] = True
            else:
                file_path = os.path.join(self.interval_dir, filename)
                validation_result[interval_type] = os.path.exists(file_path)
        return validation_result
    
    def get_missing_intervals(self) -> List[str]:
        """获取缺失的间隔音频文件"""
        validation = self.validate_interval_files()
        return [interval_type for interval_type, exists in validation.items() if not exists]
    
    def create_interval_config(self) -> Dict:
        """创建间隔配置信息"""
        return {
            'interval_dir': self.interval_dir,
            'available_types': self.get_available_types(),
            'missing_types': self.get_missing_intervals(),
            'total_types': len(self.interval_types),
            'available_count': len(self.available_intervals)
        } 