# -*- coding: utf-8 -*-
"""
LLM based Agent - 使用 LLM 智能提取年报数据
"""

import os
from typing import Dict, Optional, Any
from pathlib import Path

from utils.logger import get_logger
from extractors.pdf_extractor import PDFExtractor
from llm_agent.config import LLMConfig, AgentConfig, DEFAULT_LLM_CONFIG
from llm_agent.llm_client import create_llm_client
from llm_agent.llm_extractors import (
    LLMSectionExtractor,
    LLMTableExtractor,
    LLMMetadataExtractor
)

logger = get_logger(__name__)

class LLMBasedAgent:
    """
    基于 LLM 的年报数据提取代理
    
    相比传统方法的优势:
    1. 理解年报结构的语义含义
    2. 处理多种格式变化的表格
    3. 自动适应不同的表达方式
    4. 更高的准确度和鲁棒性
    """
    
    def __init__(self, llm_config: Optional[LLMConfig] = None):
        """初始化 LLM Agent
        
        Args:
            llm_config: LLM 配置（可选，使用默认配置）
        """
        self.config = llm_config or DEFAULT_LLM_CONFIG
        self.pdf_extractor = PDFExtractor()
        self.llm_client = create_llm_client(self.config)
        
        self.section_extractor = LLMSectionExtractor(self.llm_client)
        self.table_extractor = LLMTableExtractor(self.llm_client)
        self.metadata_extractor = LLMMetadataExtractor(self.llm_client)
        
        self.logger = logger
    
    def extract(self, pdf_path: str) -> Dict[str, Any]:
        """从年报 PDF 中提取固定资产增加值
        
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
            
            # 步骤 2: 提取元数据
            self.logger.info("步骤 2: 提取元数据（公司名、年份等）")
            metadata = self.metadata_extractor.extract_metadata(full_text)
            
            # 步骤 3: 使用 LLM 定位"合并财务报表项目注释"章节
            self.logger.info("步骤 3: 使用 LLM 定位合并财务报表项目注释章节")
            notes_result = self.section_extractor.locate_section(
                full_text,
                "合并财务报表项目注释"
            )
            
            if not notes_result.get("found"):
                return self._error_result(
                    "未找到合并财务报表项目注释章节",
                    metadata
                )
            
            notes_text = notes_result.get("content", "")
            
            # 步骤 4: 使用 LLM 定位"固定资产"子章节
            self.logger.info("步骤 4: 使用 LLM 定位固定资产子章节")
            assets_result = self.section_extractor.locate_section(
                notes_text,
                "固定资产"
            )
            
            if not assets_result.get("found"):
                return self._error_result(
                    "未找到固定资产子章节",
                    metadata
                )
            
            assets_text = assets_result.get("content", "")
            
            # 步骤 5: 使用 LLM 识别表格
            self.logger.info("步骤 5: 使用 LLM 识别表格")
            tables_result = self.table_extractor.identify_tables(assets_text)
            
            tables = tables_result.get("tables", [])
            if not tables:
                return self._error_result(
                    "未找到固定资产表格",
                    metadata
                )
            
            # 步骤 6: 从表格中提取"本期增加"数据
            self.logger.info("步骤 6: 从表格提取本期增加数据")
            best_result = None
            highest_confidence = 0
            
            for idx, table in enumerate(tables):
                table_text = self._format_table_for_llm(table)
                extraction_result = self.table_extractor.extract_from_table(table_text)
                
                confidence = extraction_result.get("confidence", 0)
                if confidence > highest_confidence:
                    highest_confidence = confidence
                    best_result = extraction_result
            
            if not best_result or not best_result.get("success"):
                return self._error_result(
                    "无法从表格提取数据",
                    metadata
                )
            
            # 步骤 7: 格式化和验证结果
            self.logger.info("步骤 7: 格式化结果")
            final_result = self._format_result(
                metadata,
                best_result
            )
            
            self.logger.info(f"提取完成: {metadata.get('company_name')} "
                           f"{metadata.get('year')}年 "
                           f"固定资产增加值 {final_result.get('fixed_assets_added')}")
            
            return final_result
        
        except Exception as e:
            self.logger.error(f"处理失败: {e}", exc_info=True)
            return self._error_result(f"处理失败: {str(e)}")
    
    def _format_table_for_llm(self, table: Dict[str, Any]) -> str:
        """将表格字典格式化为 LLM 可以理解的文本
        
        Args:
            table: 表格字典
        
        Returns:
            str: 格式化的表格文本
        """
        headers = table.get("headers", [])
        rows = table.get("rows", [])
        
        # 构建表格文本
        lines = []
        if headers:
            lines.append("| " + " | ".join(headers) + " |")
            lines.append("|" + "---|" * len(headers))
        
        for row in rows:
            lines.append("| " + " | ".join(str(x) for x in row) + " |")
        
        return "\n".join(lines)
    
    def _format_result(self, metadata: Dict[str, Any], 
                      extraction: Dict[str, Any]) -> Dict[str, Any]:
        """格式化最终结果
        
        Args:
            metadata: 元数据
            extraction: 提取的数据
        
        Returns:
            Dict: 格式化后的结果
        """
        return {
            "status": "success",
            "company_name": metadata.get("company_name", "未知"),
            "year": metadata.get("year", 0),
            "fixed_assets_added": extraction.get("normalized_value", 0),
            "currency": metadata.get("currency", "CNY"),
            "unit": metadata.get("unit", "元"),
            "source_section": "合并财务报表项目注释 - 固定资产",
            "confidence": extraction.get("confidence", 0),
            "reasoning": extraction.get("reasoning", "")
        }
    
    def _error_result(self, message: str, 
                     metadata: Optional[Dict] = None) -> Dict[str, Any]:
        """生成错误结果
        
        Args:
            message: 错误信息
            metadata: 可选的元数据
        
        Returns:
            Dict: 错误结果
        """
        return {
            "status": "error",
            "message": message,
            "company_name": metadata.get("company_name") if metadata else "未知",
            "year": metadata.get("year") if metadata else 0,
            "fixed_assets_added": None,
            "confidence": 0.0
        }
