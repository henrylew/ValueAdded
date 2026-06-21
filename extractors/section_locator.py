import re
from typing import Tuple, Dict
from utils.logger import get_logger
from utils.text_utils import find_section, normalize_column_name

logger = get_logger(__name__)

class SectionLocator:
    """
    章节定位器
    用于在年报中定位"合并财务报表项目注释"和"固定资产"等章节
    """
    
    # 关键章节名称
    MERGED_NOTES_SECTION = "合并财务报表项目注释"
    FIXED_ASSETS_SUBSECTION = "固定资产"
    
    def __init__(self):
        self.logger = logger
    
    def locate_merged_notes(self, text: str) -> Tuple[int, int]:
        """
        定位"合并财务报表项目注释"章节
        
        Args:
            text: 全文本
        
        Returns:
            Tuple[int, int]: (起始位置, 结束位置)
        """
        patterns = [
            self.MERGED_NOTES_SECTION,
            "合并财务报表附注",
            "财务报表项目注释",
            "附注"
        ]
        
        for pattern in patterns:
            start_pos = text.find(pattern)
            if start_pos != -1:
                self.logger.info(f"找到章节: {pattern} (位置: {start_pos})")
                
                # 查找下一个同级章节作为结束位置
                # 简单起见，返回一个大范围
                return start_pos, len(text)
        
        self.logger.warning("未找到'合并财务报表项目注释'章节")
        return -1, -1
    
    def locate_fixed_assets(self, text: str, start_pos: int = 0) -> Tuple[int, int]:
        """
        定位"固定资产"子章节
        
        Args:
            text: 全文本
            start_pos: 搜索起始位置
        
        Returns:
            Tuple[int, int]: (起始位置, 结束位置)
        """
        patterns = [
            self.FIXED_ASSETS_SUBSECTION,
            "固定资产说明",
            "固定资产减值"
        ]
        
        for pattern in patterns:
            pos = text.find(pattern, start_pos)
            if pos != -1:
                self.logger.info(f"找到子章节: {pattern} (位置: {pos})")
                
                # 查找下一个同级子章节作为结束位置
                # 寻找下一个以"（"开头的编号章节
                next_section = re.search(r'\n\s*[（(][0-9]+[）)\]]', text[pos + len(pattern):])
                if next_section:
                    end_pos = pos + len(pattern) + next_section.start()
                else:
                    end_pos = len(text)
                
                return pos, end_pos
        
        self.logger.warning("未找到'固定资产'子章节")
        return -1, -1
    
    def extract_subsection(self, text: str, start_pos: int, end_pos: int) -> str:
        """
        提取章节文本
        
        Args:
            text: 全文本
            start_pos: 起始位置
            end_pos: 结束位置
        
        Returns:
            str: 章节文本
        """
        if start_pos < 0 or end_pos < 0:
            return ""
        return text[start_pos:end_pos]
