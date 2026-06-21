import re
from typing import List, Tuple

def clean_text(text: str) -> str:
    """
    清理文本：移除额外空格、换行等
    
    Args:
        text: 原始文本
    
    Returns:
        str: 清理后的文本
    """
    # 移除多余空格
    text = re.sub(r'\s+', ' ', text)
    # 移除首尾空格
    text = text.strip()
    return text

def find_section(text: str, section_name: str, context_length: int = 1000) -> Tuple[str, int]:
    """
    在文本中查找章节，返回该章节内容及起始位置
    
    Args:
        text: 全文本
        section_name: 章节名称
        context_length: 返回的上下文长度
    
    Returns:
        Tuple[str, int]: (章节内容, 位置)
    """
    # 尝试多种查找模式（考虑中文排版的变化）
    patterns = [
        section_name,
        section_name.replace(' ', ''),
        re.sub(r'[\s\u3000]+', '', section_name)  # 移除中文空格
    ]
    
    for pattern in patterns:
        pos = text.find(pattern)
        if pos != -1:
            start = max(0, pos - context_length)
            end = min(len(text), pos + context_length)
            return text[start:end], pos
    
    return "", -1

def extract_numbers(text: str) -> List[float]:
    """
    从文本中提取所有数字
    
    Args:
        text: 文本
    
    Returns:
        List[float]: 数字列表
    """
    # 匹配整数和小数
    pattern = r'-?\d+[,\.]?\d*'
    matches = re.findall(pattern, text)
    
    numbers = []
    for match in matches:
        # 处理千分位
        clean_num = match.replace(',', '')
        try:
            numbers.append(float(clean_num))
        except ValueError:
            pass
    
    return numbers

def normalize_column_name(name: str) -> str:
    """
    规范化列名
    
    Args:
        name: 原始列名
    
    Returns:
        str: 规范化后的列名
    """
    # 移除空格和特殊字符
    name = re.sub(r'[\s\u3000]+', '', name)
    return name.lower()

def is_added_column(col_name: str) -> bool:
    """
    判断是否是"本期增加"列
    
    Args:
        col_name: 列名
    
    Returns:
        bool: 是否匹配
    """
    keywords = ['本期增加', '当期增加', '增加额', 'additions']
    normalized = normalize_column_name(col_name)
    
    for keyword in keywords:
        if normalize_column_name(keyword) in normalized or normalized in normalize_column_name(keyword):
            return True
    return False
