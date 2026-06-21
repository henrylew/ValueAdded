# -*- coding: utf-8 -*-
"""
LLM Agent 配置
"""

from enum import Enum
from typing import Optional

class LLMProvider(Enum):
    """LLM 提供商"""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    DEEPSEEK = "deepseek"
    ZHIPU = "zhipu"  # 智谱清言
    LOCAL = "local"  # 本地模型

class LLMConfig:
    """LLM 配置"""
    
    def __init__(
        self,
        provider: LLMProvider = LLMProvider.DEEPSEEK,
        model: str = "deepseek-chat",
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        timeout: int = 30
    ):
        self.provider = provider
        self.model = model
        self.api_key = api_key
        self.base_url = base_url
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.timeout = timeout

class AgentConfig:
    """Agent 配置"""
    
    # 提示词模板
    SYSTEM_PROMPT = """你是一个专业的财务报表分析专家。你的任务是帮助用户从中国上市公司年报中提取关键财务数据。

你需要:
1. 理解年报的结构和内容
2. 准确定位和解析财务数据
3. 处理各种格式的表格和数据
4. 返回结构化的 JSON 格式结果

回答时要准确、严谨，并说明你的推理过程。"""
    
    # 章节定位提示词
    LOCATE_SECTION_PROMPT = """请在以下年报文本中定位 '{section_name}' 章节。

要求:
1. 找到章节标题的确切位置
2. 确定章节的边界（开始和结束位置）
3. 提取章节的完整内容
4. 返回 JSON 格式: {"found": true/false, "content": "...", "start": int, "end": int}

年报文本段落 (字符 {start}-{end}):
{text}

请分析并返回 JSON 格式的结果。"""
    
    # 表格识别提示词
    IDENTIFY_TABLE_PROMPT = """请从以下文本中识别所有的财务表格。

要求:
1. 找到所有表格的位置
2. 提取表格结构（列名和行数据）
3. 识别表格的类型（如：固定资产表、明细表等）
4. 返回 JSON 格式的表格列表

文本内容:
{text}

返回格式:
{{
  "tables": [
    {{
      "type": "表格类型",
      "headers": ["列1", "列2", ...],
      "rows": [[...], [...], ...],
      "position": {{"start": int, "end": int}}
    }}
  ]
}}"""
    
    # 数据提取提示词
    EXTRACT_DATA_PROMPT = """请从以下固定资产表格中提取 '本期增加' 数据。

要求:
1. 识别 '本期增加' 列
2. 找到合计行或汇总数据
3. 提取精确的数值
4. 注意金额单位（元、万元、百万元等）
5. 返回标准化的金额

表格内容:
{table_text}

返回格式:
{{
  "success": true/false,
  "added_column": "列名",
  "total_value": 数值,
  "unit": "单位",
  "normalized_value": 标准化后的数值（以元为单位）,
  "confidence": 0.0-1.0,
  "reasoning": "推理过程"
}}"""
    
    # 元数据提取提示词
    EXTRACT_METADATA_PROMPT = """请从年报中提取以下元数据:
1. 公司名称
2. 报告年份
3. 货币单位
4. 审计意见

年报文本前 2000 字:
{text}

返回格式:
{{
  "company_name": "公司名",
  "year": 年份,
  "currency": "CNY/USD/HKD",
  "unit": "元/万元",
  "audit_opinion": "审计意见"
}}"""

# 默认配置
DEFAULT_LLM_CONFIG = LLMConfig(
    provider=LLMProvider.DEEPSEEK,
    model="deepseek-chat",
    temperature=0.3,  # 较低温度以获得更稳定的结果
    max_tokens=2000
)
