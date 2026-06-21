import re
import pandas as pd
from typing import List, Dict, Tuple
from utils.logger import get_logger
from utils.text_utils import is_added_column, normalize_column_name, extract_numbers

logger = get_logger(__name__)

class TableParser:
    """
    表格解析器
    用于解析固定资产表格并提取"本期增加"列
    """
    
    def __init__(self):
        self.logger = logger
    
    def find_tables(self, text: str) -> List[str]:
        """
        从文本中查找表格
        使用正则表达式查找可能的表格结构
        
        Args:
            text: 包含表格的文本
        
        Returns:
            List[str]: 可能的表格文本列表
        """
        # 简化的表格检测：查找连续的数字行
        lines = text.split('\n')
        tables = []
        current_table = []
        
        for line in lines:
            line = line.strip()
            if not line:
                if current_table:
                    tables.append('\n'.join(current_table))
                    current_table = []
            else:
                # 检查是否包含数字或表格特征
                if self._is_table_line(line):
                    current_table.append(line)
        
        if current_table:
            tables.append('\n'.join(current_table))
        
        self.logger.info(f"找到 {len(tables)} 个可能的表格")
        return tables
    
    def _is_table_line(self, line: str) -> bool:
        """
        判断一行是否属于表格
        
        Args:
            line: 文本行
        
        Returns:
            bool: 是否是表格行
        """
        # 包含数字
        if re.search(r'\d', line):
            return True
        # 包含表格分隔符
        if '|' in line or '│' in line:
            return True
        return False
    
    def parse_table(self, table_text: str) -> pd.DataFrame:
        """
        解析表格文本为 DataFrame
        
        Args:
            table_text: 表格文本
        
        Returns:
            pd.DataFrame: 表格数据
        """
        try:
            lines = table_text.split('\n')
            # 移除空行
            lines = [l.strip() for l in lines if l.strip()]
            
            if not lines:
                return pd.DataFrame()
            
            # 简化处理：假设第一行是列名
            # 实际可能需要更复杂的逻辑
            data = []
            for line in lines:
                cells = re.split(r'\s{2,}|\|', line)
                cells = [c.strip() for c in cells if c.strip()]
                if cells:
                    data.append(cells)
            
            if not data:
                return pd.DataFrame()
            
            # 构建 DataFrame
            df = pd.DataFrame(data[1:], columns=data[0])
            return df
        except Exception as e:
            self.logger.error(f"解析表格失败: {e}")
            return pd.DataFrame()
    
    def find_added_column(self, df: pd.DataFrame) -> str:
        """
        在 DataFrame 中查找"本期增加"列
        
        Args:
            df: 表格数据
        
        Returns:
            str: 列名
        """
        for col in df.columns:
            if is_added_column(col):
                self.logger.info(f"找到增加列: {col}")
                return col
        
        self.logger.warning("未找到'本期增加'列")
        return None
    
    def extract_total_from_column(self, df: pd.DataFrame, column: str) -> float:
        """
        从列中提取合计值
        
        Args:
            df: 表格数据
            column: 列名
        
        Returns:
            float: 合计值
        """
        try:
            # 查找"合计"行
            for idx, row in df.iterrows():
                row_text = str(row.iloc[0]).lower()
                if '合计' in row_text or '总计' in row_text:
                    value = row[column]
                    # 清理数值（移除逗号等）
                    value_str = str(value).replace(',', '').strip()
                    return float(value_str)
            
            # 如果没有找到合计行，返回最后一行
            if len(df) > 0:
                value = df.iloc[-1][column]
                value_str = str(value).replace(',', '').strip()
                return float(value_str)
        except Exception as e:
            self.logger.error(f"提取数值失败: {e}")
        
        return 0.0
