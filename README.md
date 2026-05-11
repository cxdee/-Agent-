# 自动化产品情报分析与多 Agent 协作助手

基于 LangChain 和 LangGraph 的多 Agent 智能系统

## 📋 功能特性

- **四 Agent 协作**: Planner（规划）、Searcher（搜索）、Analyst（分析）、Writer（输出）
- **自动情报收集**: 多维度市场信息自动搜集
- **深度分析**: AI 驱动的洞察提取和趋势分析
- **专业报告**: 自动生成结构化的分析报告
- **灵活扩展**: 模块化设计，易于扩展功能

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境

复制环境配置模板并填入您的 API Key：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```env
OPENAI_API_KEY=your-actual-api-key-here
MODEL_NAME=gpt-4
```

### 3. 运行程序

**交互模式：**
```bash
python main.py
```

**演示模式：**
```bash
python main.py --demo
```

**命令行快速测试：**
```bash
python main.py --test "分析特斯拉在中国市场的竞争策略"
```

## 📖 使用说明

### 交互模式

运行 `python main.py` 后选择模式 1，进入交互模式：

```
欢迎使用产品情报分析助手！
输入您想要分析的产品或主题，系统将自动完成：
  1. 信息搜集
  2. 深度分析
  3. 报告生成
```

示例输入：
```
请分析特斯拉 Model 3 在中国电动汽车市场的竞争优势
```

### 支持的分析类型

1. **单一产品分析**: 分析某个产品的市场表现
2. **竞品对比**: 比较多个竞争产品的特点和策略
3. **趋势分析**: 研究行业发展趋势和预测
4. **市场机会识别**: 发现潜在的商业机会

## 🔧 技术架构

### Agent 职责

| Agent | 职责 | 工具权限 |
|-------|------|---------|
| Planner | 任务规划和流程协调 | 仅内部协调工具 |
| Searcher | 信息搜集和验证 | web_search, web_crawl |
| Analyst | 数据分析和洞察提取 | 分析和推理工具 |
| Writer | 报告生成和格式化 | 文档生成工具 |

### 工作流程

```
用户输入 → Planner 分析需求 → Searcher 搜集信息
       → Analyst 深度分析 → Writer 生成报告 → 用户
```

### 核心文件

- `main.py`: 主程序，包含所有 Agent 实现
- `requirements.txt`: Python 依赖列表
- `.env.example`: 环境配置模板

## ⚙️ 配置选项

### 环境变量

| 变量名 | 默认值 | 说明 |
|--------|--------|------|
| OPENAI_API_KEY | - | OpenAI API 密钥（必需） |
| MODEL_NAME | gpt-4 | 使用的模型 |
| TEMPERATURE | 0.7 | 生成温度参数 |
| MAX_SEARCH_RESULTS | 5 | 最大搜索结果数 |
| LOG_LEVEL | INFO | 日志级别 |

### 无 API Key 运行

系统支持无 API Key 的模拟模式，可以进行基本功能测试：

```bash
# 不设置 OPENAI_API_KEY，系统将使用模拟数据
export OPENAI_API_KEY=""
python main.py
```

## 📊 输出示例

系统生成的报告包含以下部分：

1. **执行摘要**: 核心结论的简要概述
2. **关键发现**: 主要的分析洞察
3. **商业机会**: 识别出的市场机会
4. **潜在风险**: 需要注意的风险点
5. **建议方案**: 可执行的行动建议
6. **附录**: 数据来源和方法论说明

## 🛠️ 扩展开发

### 添加新的 Agent

```python
class NewAgent(BaseAgent):
    def __init__(self):
        system_prompt = "新 Agent 的系统提示词..."
        super().__init__("NewAgent", "新角色", system_prompt)
    
    def execute(self, state: AgentState) -> AgentState:
        # 实现执行逻辑
        return state
```

### 注册新 Agent 到工作流

```python
orchestrator.workflow.add_node("new_agent", new_agent_node)
orchestrator.workflow.add_edge("current", "new_agent")
```

## 📝 示例查询

以下是一些可以尝试的查询：

```
1. 分析苹果 iPhone 在高端智能手机市场的竞争地位
2. 对比特斯拉和比亚迪的电动汽车技术路线
3. 研究人工智能在医疗健康行业的应用前景
4. 分析新能源充电站市场的投资机会
5. 评估直播电商对传统零售的影响
```

## ⚠️ 注意事项

1. **API Key 安全**: 不要将真实的 API Key 提交到代码仓库
2. **网络访问**: 搜索功能需要访问互联网
3. **数据验证**: AI 生成的分析结果仅供参考，建议结合专业判断
4. **使用限制**: 遵守 OpenAI API 的使用政策和配额限制

## 🔍 故障排除

### 常见问题

**Q: 搜索功能不工作**
A: 确保已安装 `duckduckgo-search` 并检查网络连接

**Q: 报告生成失败**
A: 检查 OpenAI API Key 是否有效，以及 API 配额是否充足

**Q: 程序运行缓慢**
A: 可以减少 `MAX_SEARCH_RESULTS` 或使用更快的模型

### 调试模式

启用详细日志：

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 📄 许可证

本项目仅供参考和学习使用。

## 🤝 联系方式

如有问题或建议，请通过以下方式联系：

- 提交 Issue
- 发送邮件至技术支持邮箱

---

**版本**: 1.0  
**更新日期**: 2024
