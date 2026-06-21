# -*- coding: utf-8 -*-
"""
LLM 特定任务的提取器
"""

import json
from typing import Dict, List, Any, Optional, Tuple
from utils.logger import get_logger
from llm_agent.llm_client import LLMClient
from llm_agent.config import AgentConfig

logger = get_logger(__name__)

class LLMSectionExtractor:
    """LLM 章节提取器"""
    
    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client
        self.logger = logger
    
    def locate_section(self, text: str, section_name: str) -> Dict[str, Any]:
        """使用 LLM 定位章节
        
        Args:
            text: 年报文本
            section_name: 要查找的章节名称
        
        Returns:
            Dict: 包含章节位置和内容的字典
        """
        # 如果文本过长，分页处理
        if len(text) > 50000:
            # 查找关键词位置
            start = text.find(section_name)
            if start == -1:
                return {"found": False, "message": f"在文本中未找到 '{section_name}'"}
            
            # 提取前后各 10000 字符
            text_start = max(0, start - 5000)
            text_end = min(len(text), start + 15000)
            excerpt = text[text_start:text_end]
        else:
            excerpt = text
            text_start = 0
        
        prompt = AgentConfig.LOCATE_SECTION_PROMPT.format(
            section_name=section_name,
            start=text_start,
            end=text_start + len(excerpt),
            text=excerpt
        )
        
        self.logger.info(f"使用 LLM 定位章节: {section_name}")
        
        try:
            response = self.llm.call(prompt, system_prompt=AgentConfig.SYSTEM_PROMPT)
            result = self.llm.parse_json_response(response)
            
            if result.get("found"):
                self.logger.info(f"成功定位章节: {section_name}")
            else:
                self.logger.warning(f"未找到章节: {section_name}")
            
            return result
        except Exception as e:
            self.logger.error(f"LLM 定位章节失败: {e}")
            return {"found": False, "error": str(e)}

class LLMTableExtractor:
    """LLM 表格提取器"""
    
    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client
        self.logger = logger
    
    def identify_tables(self, text: str) -> Dict[str, Any]:
        """使用 LLM 识别表格
        
        Args:
            text: 包含表格的文本
        
        Returns:
            Dict: 包含表格信息的字典
        """
        prompt = AgentConfig.IDENTIFY_TABLE_PROMPT.format(text=text)
        
        self.logger.info("使用 LLM 识别表格")
        
        try:
            response = self.llm.call(prompt, system_prompt=AgentConfig.SYSTEM_PROMPT)
            result = self.llm.parse_json_response(response)
            
            tables = result.get("tables", [])
            self.logger.info(f"识别到 {len(tables)} 个表格")
            
            return result
        except Exception as e:
            self.logger.error(f"LLM 识别表格失败: {e}")
            return {"tables": [], "error": str(e)}
    
    def extract_from_table(self, table_text: str) -> Dict[str, Any]:
        """从表格中提取数据
        
        Args:
            table_text: 表格文本
        
        Returns:
            Dict: 提取的数据
        """
        prompt = AgentConfig.EXTRACT_DATA_PROMPT.format(table_text=table_text)
        
        self.logger.info("使用 LLM 从表格提取数据")
        
        try:
            response = self.llm.call(prompt, system_prompt=AgentConfig.SYSTEM_PROMPT)
            result = self.llm.parse_json_response(response)
            
            return result
        except Exception as e:
            self.logger.error(f"LLM 提取数据失败: {e}")
            return {"success": False, "error": str(e)}

class LLMMetadataExtractor:
    """LLM 元数据提取器"""
    
    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client
        self.logger = logger
    
    def extract_metadata(self, text: str) -> Dict[str, Any]:
        """使用 LLM 提取元数据
        
        Args:
            text: 年报文本
        
        Returns:
            Dict: 元数据
        """
        # 只使用前 2000 字
        excerpt = text[:2000]
        
        prompt = AgentConfig.EXTRACT_METADATA_PROMPT.format(text=excerpt)
        
        self.logger.info("使用 LLM 提取元数据")
        
        try:
            response = self.llm.call(prompt, system_prompt=AgentConfig.SYSTEM_PROMPT)
            result = self.llm.parse_json_response(response)
            
            return result
        except Exception as e:
            self.logger.error(f"LLM 提取元数据失败: {e}")
            return {
                "company_name": "未知",
                "year": 0,
                "currency": "CNY",
                "unit": "元",
                "error": str(e)
            }
