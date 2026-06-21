# 年报固定资产增加值提取 Agent

自动从中国 A 股上市公司年报（PDF）中提取**年度固定资产增加值**。

## 功能特性

- ✅ 自动定位"合并财务报表项目注释"章节
- ✅ 自动定位"固定资产"子标题
- ✅ 智能识别并解析财务表格
- ✅ 提取"本期增加"列的合计值
- ✅ 支持批量处理多个年报
- ✅ 输出结构化 JSON 数据

## 安装

```bash
pip install -r requirements.txt
```

## 使用方法

### 单个年报处理

```python
from agent import FixedAssetsAgent

agent = FixedAssetsAgent()
result = agent.extract('年报.pdf')

print(result)
# {
#     'company_name': '...',
#     'year': 2023,
#     'fixed_assets_added': 1234567.89,
#     'currency': 'CNY',
#     'source_table': {...}
# }
```

### 批量处理

```bash
python extract_batch.py --input ./reports --output ./results
```

## 工程结构

```
.
├── README.md
├── requirements.txt
├── agent.py                 # 主 Agent 类
├── extractors/
│   ├── __init__.py
│   ├── pdf_extractor.py     # PDF 文本提取
│   ├── section_locator.py   # 章节定位
│   ├── table_parser.py      # 表格解析
│   └── value_extractor.py   # 数值提取
├── utils/
│   ├── __init__.py
│   ├── text_utils.py        # 文本处理工具
│   ├── table_utils.py       # 表格处理工具
│   └── logger.py            # 日志
├── extract_batch.py         # 批量提取脚本
├── tests/
│   ├── __init__.py
│   └── test_agent.py
└── examples/
    └── example_usage.py
```

## 依赖

- `pdfminer.six`: PDF 文本提取
- `pandas`: 表格处理
- `python-pptx`: 可选，用于处理年报中的某些特殊格式

## 输出格式

```json
{
  "status": "success",
  "company_name": "示例公司",
  "year": 2023,
  "fixed_assets_added": 1234567.89,
  "currency": "CNY",
  "unit": "元",
  "source_section": "合并财务报表项目注释 - 固定资产",
  "confidence": 0.95,
  "raw_table": {...}
}
```

## 许可证

MIT
