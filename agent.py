from pathlib import Path
from typing import Dict, Optional
from utils.logger import get_logger
from extractors import (
    PDFExtractor,
    SectionLocator,
    TableParser,
    ValueExtractor
)

logger = get_logger(__name__)

class FixedAssetsAgent:
    """
    年报固定资产增加值提取 Agent
    
    工作流程：
    1. 提取 PDF 文本
    2. 定位"合并财务报表项目注释"章节
    3. 在该章节中定位"固定资产"子章节
    4. 解析该子章节中的表格
    5. 提取"本期增加"列的合计值
    6. 返回结构化结果
    """
    
    def __init__(self):
        self.pdf_extractor = PDFExtractor()
        self.section_locator = SectionLocator()
        self.table_parser = TableParser()
        self.value_extractor = ValueExtractor()
        self.logger = logger
    
    def extract(self, pdf_path: str) -> Dict:
        """
        从年报 PDF 中提取年度固定资产增加值
        
        Args:
            pdf_path: PDF 文件路径
        
        Returns:
            Dict: 提取结果
        """
        try:
            self.logger.info(f"开始处理: {pdf_path}")
            
            # 步骤 1: 提取 PDF 文本
            self.logger.info("步骤 1: 提取 PDF 文本")
            full_text = self.pdf_extractor.extract_text(pdf_path)
            
            if not full_text:
                return self._error_result("无法提取 PDF 文本")
            
            # 步骤 2: 定位"合并财务报表项目注释"章节
            self.logger.info("步骤 2: 定位合并财务报表项目注释章节")
            notes_start, notes_end = self.section_locator.locate_merged_notes(full_text)
            
            if notes_start < 0:
                return self._error_result("未找到'合并财务报表项目注释'章节")
            
            notes_text = full_text[notes_start:notes_end]
            
            # 步骤 3: 定位"固定资产"子章节
            self.logger.info("步骤 3: 定位固定资产子章节")
            assets_start, assets_end = self.section_locator.locate_fixed_assets(notes_text)
            
            if assets_start < 0:
                return self._error_result("未找到'固定资产'子章节")
            
            assets_text = notes_text[assets_start:assets_end]
            
            # 步骤 4: 解析表格
            self.logger.info("步骤 4: 解析表格")
            tables = self.table_parser.find_tables(assets_text)
            
            if not tables:
                return self._error_result("未找到表格")
            
            # 步骤 5: 从表格中提取"本期增加"值
            self.logger.info("步骤 5: 提取数值")
            result_value = 0.0
            
            for table_text in tables:
                df = self.table_parser.parse_table(table_text)
                if df.empty:
                    continue
                
                added_col = self.table_parser.find_added_column(df)
                if added_col:
                    value = self.table_parser.extract_total_from_column(df, added_col)
                    if value > result_value:
                        result_value = value
            
            # 步骤 6: 提取元数据并格式化结果
            self.logger.info("步骤 6: 格式化结果")
            company_name = self.value_extractor.extract_company_name(full_text)
            year = self.value_extractor.extract_year(full_text)
            currency_info = self.value_extractor.extract_currency_unit(full_text)
            
            # 规范化金额
            normalized_value = self.value_extractor.normalize_amount(
                result_value,
                currency_info["unit"]
            )
            
            result = self.value_extractor.format_result(
                company_name=company_name,
                year=year,
                value=normalized_value,
                currency=currency_info["currency"],
                unit=currency_info["unit"],
                confidence=0.8 if result_value > 0 else 0.0
            )
            
            self.logger.info(f"提取完成: {company_name} {year}年 固定资产增加值 {normalized_value}")
            return result
        
        except Exception as e:
            self.logger.error(f"处理失败: {e}", exc_info=True)
            return self._error_result(str(e))
    
    def _error_result(self, message: str) -> Dict:
        """
        生成错误结果
        
        Args:
            message: 错误信息
        
        Returns:
            Dict: 错误结果
        """
        return {
            "status": "error",
            "message": message,
            "fixed_assets_added": None,
            "confidence": 0.0
        }
