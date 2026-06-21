#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LLM Agent 使用示例
"""

import json
import os
from pathlib import Path
from llm_agent import LLMBasedAgent, LLMConfig, LLMProvider

def example_1_basic_usage():
    """
    示例 1: 基础使用 - 使用默认配置（DeepSeek）
    """
    print("\n" + "="*50)
    print("示例 1: 基础使用")
    print("="*50)
    
    # 需要设置环境变量: DEEPSEEK_API_KEY
    if not os.getenv("DEEPSEEK_API_KEY"):
        print("⚠️  请设置 DEEPSEEK_API_KEY 环境变量")
        print("   export DEEPSEEK_API_KEY=sk-xxxxx")
        return
    
    # 创建 Agent（使用默认配置）
    agent = LLMBasedAgent()
    
    # 处理年报
    pdf_path = "annual_report.pdf"
    if not Path(pdf_path).exists():
        print(f"❌ 文件不存在: {pdf_path}")
        print("   请将年报 PDF 放在当前目录并命名为 annual_report.pdf")
        return
    
    result = agent.extract(pdf_path)
    print("\n提取结果:")
    print(json.dumps(result, ensure_ascii=False, indent=2))

def example_2_custom_config():
    """
    示例 2: 自定义配置 - 使用 OpenAI
    """
    print("\n" + "="*50)
    print("示例 2: 自定义配置（OpenAI）")
    print("="*50)
    
    if not os.getenv("OPENAI_API_KEY"):
        print("⚠️  请设置 OPENAI_API_KEY 环境变量")
        print("   export OPENAI_API_KEY=sk-xxxxx")
        return
    
    # 创建自定义配置
    config = LLMConfig(
        provider=LLMProvider.OPENAI,
        model="gpt-4-turbo",
        temperature=0.3
    )
    
    # 创建 Agent
    agent = LLMBasedAgent(llm_config=config)
    
    # 处理年报
    pdf_path = "annual_report.pdf"
    if not Path(pdf_path).exists():
        print(f"❌ 文件不存在: {pdf_path}")
        return
    
    result = agent.extract(pdf_path)
    print("\n提取结果:")
    print(json.dumps(result, ensure_ascii=False, indent=2))

def example_3_batch_processing():
    """
    示例 3: 批量处理多个年报
    """
    print("\n" + "="*50)
    print("示例 3: 批量处理")
    print("="*50)
    
    if not os.getenv("DEEPSEEK_API_KEY"):
        print("⚠️  请设置 DEEPSEEK_API_KEY 环境变量")
        return
    
    # 创建 Agent
    agent = LLMBasedAgent()
    
    # 处理目录中的所有 PDF
    input_dir = Path("./reports")
    output_dir = Path("./results_llm")
    
    output_dir.mkdir(exist_ok=True)
    
    pdf_files = list(input_dir.glob("*.pdf"))
    if not pdf_files:
        print(f"❌ 在 {input_dir} 中未找到 PDF 文件")
        return
    
    results = []
    for idx, pdf_file in enumerate(pdf_files, 1):
        print(f"\n[{idx}/{len(pdf_files)}] 处理: {pdf_file.name}")
        result = agent.extract(str(pdf_file))
        results.append(result)
        
        # 保存单个结果
        output_file = output_dir / f"{pdf_file.stem}_llm.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
    
    # 保存汇总结果
    summary_file = output_dir / "summary_llm.json"
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print(f"\n✅ 处理完成！")
    print(f"   成功: {sum(1 for r in results if r['status'] == 'success')}")
    print(f"   失败: {sum(1 for r in results if r['status'] == 'error')}")
    print(f"   结果保存到: {output_dir}")

def example_4_with_zhipu():
    """
    示例 4: 使用智谱清言 API
    """
    print("\n" + "="*50)
    print("示例 4: 智谱清言")
    print("="*50)
    
    if not os.getenv("ZHIPU_API_KEY"):
        print("⚠️  请设置 ZHIPU_API_KEY 环境变量")
        print("   export ZHIPU_API_KEY=xxxxx")
        return
    
    # 创建智谱配置
    config = LLMConfig(
        provider=LLMProvider.ZHIPU,
        model="glm-4",
        temperature=0.3
    )
    
    # 创建 Agent
    agent = LLMBasedAgent(llm_config=config)
    
    # 处理年报
    pdf_path = "annual_report.pdf"
    if not Path(pdf_path).exists():
        print(f"❌ 文件不存在: {pdf_path}")
        return
    
    result = agent.extract(pdf_path)
    print("\n提取结果:")
    print(json.dumps(result, ensure_ascii=False, indent=2))

if __name__ == '__main__':
    print("""
╔══════════════════════════════════════════════════╗
║     LLM Agent 使用示例                          ║
║     基于 LLM 的智能年报数据提取                  ║
╚══════════════════════════════════════════════════╝
    """)
    
    print("""
可用的示例:
1. 基础使用 (DeepSeek)
2. 自定义配置 (OpenAI)
3. 批量处理
4. 智谱清言

请根据需要运行相应的示例。
    """)
    
    # 取消下面的注释来运行特定示例
    # example_1_basic_usage()
    # example_2_custom_config()
    # example_3_batch_processing()
    # example_4_with_zhipu()
