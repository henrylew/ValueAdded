# -*- coding: utf-8 -*-
"""
LLM 客户端
"""

import json
import os
from typing import Dict, Optional, Any
from abc import ABC, abstractmethod
from utils.logger import get_logger
from llm_agent.config import LLMConfig, LLMProvider

logger = get_logger(__name__)

class LLMClient(ABC):
    """LLM 客户端基类"""
    
    def __init__(self, config: LLMConfig):
        self.config = config
        self.logger = logger
    
    @abstractmethod
    def call(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """调用 LLM
        
        Args:
            prompt: 用户提示
            system_prompt: 系统提示
        
        Returns:
            str: LLM 响应
        """
        pass
    
    def parse_json_response(self, response: str) -> Dict[str, Any]:
        """解析 JSON 响应
        
        Args:
            response: LLM 响应
        
        Returns:
            Dict: 解析后的 JSON
        """
        try:
            # 尝试直接解析
            return json.loads(response)
        except json.JSONDecodeError:
            # 尝试提取 JSON 块
            import re
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                try:
                    return json.loads(json_match.group())
                except:
                    self.logger.warning(f"无法解析 JSON: {response[:200]}")
                    return {"error": "无法解析响应"}
            return {"error": "响应中未找到 JSON"}

class DeepSeekClient(LLMClient):
    """DeepSeek API 客户端"""
    
    def __init__(self, config: LLMConfig):
        super().__init__(config)
        self.api_key = config.api_key or os.getenv("DEEPSEEK_API_KEY")
        self.base_url = config.base_url or "https://api.deepseek.com"
        
        if not self.api_key:
            raise ValueError("DEEPSEEK_API_KEY 未设置")
        
        try:
            from openai import OpenAI
            self.client = OpenAI(
                api_key=self.api_key,
                base_url=self.base_url
            )
        except ImportError:
            raise ImportError("请安装 openai: pip install openai")
    
    def call(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """调用 DeepSeek API"""
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = self.client.chat.completions.create(
                model=self.config.model,
                messages=messages,
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens,
                timeout=self.config.timeout
            )
            
            return response.choices[0].message.content
        except Exception as e:
            self.logger.error(f"DeepSeek API 调用失败: {e}")
            raise

class OpenAIClient(LLMClient):
    """OpenAI API 客户端"""
    
    def __init__(self, config: LLMConfig):
        super().__init__(config)
        self.api_key = config.api_key or os.getenv("OPENAI_API_KEY")
        
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY 未设置")
        
        try:
            from openai import OpenAI
            self.client = OpenAI(api_key=self.api_key)
        except ImportError:
            raise ImportError("请安装 openai: pip install openai")
    
    def call(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """调用 OpenAI API"""
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = self.client.chat.completions.create(
                model=self.config.model,
                messages=messages,
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens,
                timeout=self.config.timeout
            )
            
            return response.choices[0].message.content
        except Exception as e:
            self.logger.error(f"OpenAI API 调用失败: {e}")
            raise

class ZhipuClient(LLMClient):
    """智谱清言 API 客户端"""
    
    def __init__(self, config: LLMConfig):
        super().__init__(config)
        self.api_key = config.api_key or os.getenv("ZHIPU_API_KEY")
        
        if not self.api_key:
            raise ValueError("ZHIPU_API_KEY 未设置")
        
        try:
            from zhipuai import ZhipuAI
            self.client = ZhipuAI(api_key=self.api_key)
        except ImportError:
            raise ImportError("请安装 zhipu-ai: pip install zhipu-ai")
    
    def call(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """调用智谱清言 API"""
        try:
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = self.client.chat.completions.create(
                model=self.config.model,
                messages=messages,
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens
            )
            
            return response.choices[0].message.content
        except Exception as e:
            self.logger.error(f"智谱清言 API 调用失败: {e}")
            raise

def create_llm_client(config: LLMConfig) -> LLMClient:
    """工厂方法：创建 LLM 客户端
    
    Args:
        config: LLM 配置
    
    Returns:
        LLMClient: LLM 客户端实例
    """
    if config.provider == LLMProvider.DEEPSEEK:
        return DeepSeekClient(config)
    elif config.provider == LLMProvider.OPENAI:
        return OpenAIClient(config)
    elif config.provider == LLMProvider.ZHIPU:
        return ZhipuClient(config)
    else:
        raise ValueError(f"不支持的 LLM 提供商: {config.provider}")
