import re
from typing import Dict, Optional
from utils.logger import get_logger

logger = get_logger(__name__)

class ValueExtractor:
    """
    数值提取器
    用于从表格中精确提取年度固定资产增加值
    """
    
    def __init__(self):
        self.logger = logger
    
    def extract_company_name(self, text: str) -> str:
        """
        从年报中提取公司名称
        
        Args:
            text: 年报文本
        
        Returns:
            str: 公司名称
        """
        patterns = [
            r'([\u4e00-\u9fff]+(?:股份)?(?:有限)?(?:公司)?)',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text[:500])  # 通常在开头
            if matches:
                return matches[0]
        
        return "未知"
    
    def extract_year(self, text: str) -> int:
        """
        从年报中提取报告年份
        
        Args:
            text: 年报文本
        
        Returns:
            int: 年份
        """
        # 查找"报告期"或"年份"相关的年份
        patterns = [
            r'(20\d{2})年度',
            r'(20\d{2})年',
            r'年份.*(20\d{2})',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text[:2000])  # 在前面部分查找
            if matches:
                try:
                    return int(matches[-1])  # 返回最后一个匹配
                except:
                    pass
        
        return 0
    
    def extract_currency_unit(self, text: str) -> Dict[str, str]:
        """
        从年报中提取货币单位
        
        Args:
            text: 年报文本
        
        Returns:
            Dict: {"currency": "CNY", "unit": "元"}
        """
        result = {"currency": "CNY", "unit": "元"}
        
        # 查找货币单位说明
        patterns = [
            (r'人民币', "CNY"),
            (r'USD|美元', "USD"),
            (r'HKD|港元', "HKD"),
        ]
        
        for pattern, code in patterns:
            if re.search(pattern, text[:1000]):
                result["currency"] = code
                break
        
        # 查找金额单位（元、万元、千元等）
        unit_patterns = [
            (r'单位.*元|金额.*元', "元"),
            (r'万元', "万元"),
            (r'千元', "千元"),
        ]
        
        for pattern, unit in unit_patterns:
            if re.search(pattern, text[:2000]):
                result["unit"] = unit
                break
        
        return result
    
    def normalize_amount(self, value: float, unit: str) -> float:
        """
        规范化金额到元为单位
        
        Args:
            value: 原始数值
            unit: 单位
        
        Returns:
            float: 规范化后的数值
        """
        if unit == "万元":
            return value * 10000
        elif unit == "千元":
            return value * 1000
        elif unit == "百万元":
            return value * 1000000
        else:
            return value
    
    def format_result(self, company_name: str, year: int, value: float, 
                     currency: str, unit: str, confidence: float = 1.0) -> Dict:
        """
        格式化最终结果
        
        Args:
            company_name: 公司名称
            year: 年份
            value: 固定资产增加值
            currency: 货币代码
            unit: 单位
            confidence: 置信度
        
        Returns:
            Dict: 格式化的结果
        """
        return {
            "status": "success" if value > 0 else "warning",
            "company_name": company_name,
            "year": year,
            "fixed_assets_added": value,
            "currency": currency,
            "unit": unit,
            "source_section": "合并财务报表项目注释 - 固定资产",
            "confidence": confidence
        }
