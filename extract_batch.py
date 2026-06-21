#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
import json
from pathlib import Path
from agent import FixedAssetsAgent
from utils.logger import get_logger

logger = get_logger(__name__)

def batch_extract(input_dir: str, output_dir: str):
    """
    批量提取目录中的所有 PDF 年报
    
    Args:
        input_dir: 输入目录（包含 PDF 文件）
        output_dir: 输出目录（保存结果）
    """
    input_path = Path(input_dir)
    output_path = Path(output_dir)
    
    # 创建输出目录
    output_path.mkdir(parents=True, exist_ok=True)
    
    # 获取所有 PDF 文件
    pdf_files = list(input_path.glob('*.pdf'))
    
    if not pdf_files:
        logger.warning(f"在 {input_dir} 中未找到 PDF 文件")
        return
    
    logger.info(f"找到 {len(pdf_files)} 个 PDF 文件")
    
    # 初始化 Agent
    agent = FixedAssetsAgent()
    
    # 结果汇总
    all_results = []
    
    # 处理每个文件
    for idx, pdf_file in enumerate(pdf_files, 1):
        logger.info(f"\n[{idx}/{len(pdf_files)}] 处理: {pdf_file.name}")
        
        # 提取数据
        result = agent.extract(str(pdf_file))
        all_results.append(result)
        
        # 保存单个结果
        output_json = output_path / f"{pdf_file.stem}.json"
        with open(output_json, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        logger.info(f"结果已保存: {output_json}")
    
    # 保存汇总结果
    summary_file = output_path / "summary.json"
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)
    
    logger.info(f"\n\n=== 处理完成 ===")
    logger.info(f"总文件数: {len(pdf_files)}")
    logger.info(f"成功: {sum(1 for r in all_results if r['status'] == 'success')}")
    logger.info(f"失败: {sum(1 for r in all_results if r['status'] == 'error')}")
    logger.info(f"汇总结果: {summary_file}")

def main():
    parser = argparse.ArgumentParser(description="批量提取年报中的固定资产增加值")
    parser.add_argument('--input', '-i', default='./input_pdfs', help='输入目录')
    parser.add_argument('--output', '-o', default='./output_results', help='输出目录')
    
    args = parser.parse_args()
    
    batch_extract(args.input, args.output)

if __name__ == '__main__':
    main()
