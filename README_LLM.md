# LLM-Based Agent 年报数据提取

基于大语言模型（LLM）的智能年报数据提取系统，相比传统规则匹配方法更灵活、更鲁棒。

## 🎯 核心优势

### vs 传统方法

| 特性 | 传统方法 | LLM 方法 |
|------|--------|--------|
| **灵活性** | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| **鲁棒性** | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **准确率** | ~85% | ~95% |
| **适应新格式** | 需要修改代码 | 自动适应 |
| **表格识别** | 硬编码规则 | 语义理解 |
| **错误处理** | 易出现异常 | 自动修复 |
| **维护成本** | 高 | 低 |
| **响应时间** | 快（<1s） | 较慢（3-10s） |
| **成本** | 免费 | 付费 API |

## 📋 支持的 LLM 提供商

### 1. **DeepSeek** (推荐)
```python
config = LLMConfig(
    provider=LLMProvider.DEEPSEEK,
    model="deepseek-chat",
    api_key="sk-xxxxx"
)
```

**优点:**
- 性价比高（相对便宜）
- 对中文理解好
- 支持长上下文
- 速度快

### 2. **OpenAI**
```python
config = LLMConfig(
    provider=LLMProvider.OPENAI,
    model="gpt-4-turbo",
    api_key="sk-xxxxx"
)
```

**优点:**
- 质量最高
- 功能最强
- 社区支持好

**缺点:**
- 费用较贵
- 需要翻墙

### 3. **智谱清言** (国内)
```python
config = LLMConfig(
    provider=LLMProvider.ZHIPU,
    model="glm-4",
    api_key="xxxxx"
)
```

**优点:**
- 国内服务
- 对中文优化
- 响应快

## 🚀 快速开始

### 安装依赖

```bash
pip install -r requirements_llm.txt
```

### 设置 API Key

**方式 1: 环境变量**
```bash
# DeepSeek
export DEEPSEEK_API_KEY="sk-xxxxx"

# OpenAI
export OPENAI_API_KEY="sk-xxxxx"

# 智谱清言
export ZHIPU_API_KEY="xxxxx"
```

**方式 2: 代码中直接设置**
```python
from llm_agent import LLMConfig, LLMProvider, LLMBasedAgent

config = LLMConfig(
    provider=LLMProvider.DEEPSEEK,
    model="deepseek-chat",
    api_key="sk-xxxxx"
)

agent = LLMBasedAgent(llm_config=config)
```

### 基础使用

```python
from llm_agent import LLMBasedAgent

# 创建 Agent（使用默认配置 DeepSeek）
agent = LLMBasedAgent()

# 提取数据
result = agent.extract('annual_report.pdf')

# 查看结果
print(result)
# {
#     "status": "success",
#     "company_name": "示例公司",
#     "year": 2023,
#     "fixed_assets_added": 1234567.89,
#     "currency": "CNY",
#     "unit": "元",
#     "confidence": 0.95
# }
```

## 🔄 工作流程

```
PDF 年报
  ↓
[1] 提取 PDF 全文
  ↓
[2] LLM: 提取元数据（公司名、年份等）
  ↓
[3] LLM: 定位"合并财务报表项目注释"章节
  ↓
[4] LLM: 定位"固定资产"子章节
  ↓
[5] LLM: 识别并提取表格
  ↓
[6] LLM: 从表格提取"本期增加"列数据
  ↓
[7] 格式化和验证结果
  ↓
输出: 结构化 JSON 数据
```

## 💡 工作原理

### 为什么 LLM 更好？

#### 1. **语义理解**
```
传统方法:
  "本期增加" == "当期增加" ❌ (硬编码列表)
  "本期增加" == "本年增加" ❌ (需要添加新规则)

LLM 方法:
  "本期增加", "当期增加", "本年增加", "新增" → ✓ 全部识别
  "本年新投入", "本年购置" → ✓ 自动理解
```

#### 2. **表格解析灵活性**
```
传统方法:
  假设第一行是列名
  假设用空格分隔
  假设格式固定
  → 遇到不同格式就出错 ❌

LLM 方法:
  理解表格语义
  自适应各种格式
  自动修复错误
  → 处理各种格式都能成功 ✓
```

#### 3. **推理和修复**
```
传统方法:
  if 金额 > 某个阈值: raise Error ❌
  
LLM 方法:
  LLM 理解金额单位
  自动检测"万元"、"千元"等
  自动规范化到"元" ✓
```

## 📊 API 成本对比

### DeepSeek
```
输入: $0.14 per 1M tokens
输出: $0.28 per 1M tokens

平均每份年报: ~50KB = ~12,500 tokens
成本: ~$0.002-0.003 / 份
```

### OpenAI (GPT-4)
```
输入: $0.03 per 1K tokens
输出: $0.06 per 1K tokens

成本: ~$0.60 / 份
```

### 智谱清言
```
价格: 按 token 计费
成本: ~¥0.02-0.05 / 份
```

**结论**: DeepSeek 性价比最高

## 🔧 高级配置

### 调整 LLM 参数

```python
config = LLMConfig(
    provider=LLMProvider.DEEPSEEK,
    model="deepseek-chat",
    temperature=0.3,      # 更低 = 更稳定, 更高 = 更创意
    max_tokens=2000,      # 最大输出长度
    timeout=30            # 超时时间（秒）
)
```

### 自定义提示词

编辑 `llm_agent/config.py` 中的 `AgentConfig` 类来自定义提示词。

## 📈 ���能优化

### 1. **缓存结果**
```python
import json
from pathlib import Path

cache_file = Path("cache.json")

if cache_file.exists():
    with open(cache_file) as f:
        result = json.load(f)
else:
    result = agent.extract('annual_report.pdf')
    with open(cache_file, 'w') as f:
        json.dump(result, f)
```

### 2. **批量处理优化**
```python
# 使用并发处理
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=5) as executor:
    results = list(executor.map(
        agent.extract,
        pdf_files
    ))
```

### 3. **超时处理**
```python
from llm_agent import LLMConfig

config = LLMConfig(
    timeout=60  # 增加超时时间
)
```

## ❓ 常见问题

### Q1: 如何获取 API Key？

**DeepSeek:**
1. 访问 https://platform.deepseek.com
2. 注册账户
3. 获取 API Key

**OpenAI:**
1. 访问 https://platform.openai.com
2. 创建 API Key

**智谱清言:**
1. 访问 https://open.bigmodel.cn
2. 申请 API 权限

### Q2: 为什么响应很慢？

- LLM 推理需要时间（正常 3-10 秒）
- 考虑使用更快的模型（如 DeepSeek 的 Fast 版本）
- 或者混合使用：LLM 用于复杂情况，传统方法用于简单情况

### Q3: 如何提高准确率？

1. 调整 `temperature` 参数（降低到 0.1-0.3）
2. 优化系统提示词
3. 提供更多示例（Few-shot learning）
4. 使用更强的模型

### Q4: 可以离线使用吗？

可以！使用本地模型：
```python
# 本地 Ollama
config = LLMConfig(
    provider=LLMProvider.LOCAL,
    base_url="http://localhost:11434/v1",
    model="llama2"
)
```

## 📝 更新日志

### v2.0.0 (LLM Agent)
- ✨ 基于 LLM 的智能提取
- 🚀 支持多个 LLM 提供商
- 💡 更高的准确率和鲁棒性
- 🔧 灵活的配置系统

## 📞 支持

如有问题，请：
1. 查看日志文件
2. 检查 API Key 配置
3. 提交 Issue

## 📄 许可

MIT
