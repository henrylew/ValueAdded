#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用示例
"""

from agent import FixedAssetsAgent
import json

def example_single_file():
    """
    单个文件处理示例
    """
    print("=== 单个文件处理示例 ===")
    
    agent = FixedAssetsAgent()
    
    # 假设有一个年报 PDF
    pdf_path = "示例年报.pdf"
    
    try:
        result = agent.extract(pdf_path)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except FileNotFoundError:
        print(f"文件不存在: {pdf_path}")
        print("请将您的年报 PDF 放在当前目录并命名为: 示例年报.pdf")

def example_batch_processing():
    """
    批量处理示例
    """
    print("\n=== 批量处理示例 ===")
    print("运行以下命令进行批量处理:")
    print("python extract_batch.py --input ./reports --output ./results")

if __name__ == '__main__':
    example_single_file()
    example_batch_processing()
