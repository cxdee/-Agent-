# 自动化产品情报分析与多 Agent 协作助手

## 一、四 Agent 系统架构图

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         自动化产品情报分析系统                                │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌─────────────┐     ┌─────────────┐     ┌─────────────┐     ┌────────────┐│
│  │   Planner   │────▶│   Searcher  │────▶│   Analyst   │────▶│   Writer   ││
│  │  (全局规划者) │     │ (多模态搜集者) │     │  (深度分析师) │     │(格式化输出者)││
│  └─────────────┘     └─────────────┘     └─────────────┘     └────────────┘│
│        │                   │                   │                   │      │
│        │                   │                   │                   │      │
│        ▼                   ▼                   ▼                   ▼      │
│  ┌─────────────────────────────────────────────────────────────────────┐    │
│  │                      共享上下文池 (Shared Context)                   │    │
│  │   • 任务目标定义    • 搜集结果    • 分析洞察    • 格式化报告          │    │
│  │   • 执行状态追踪    • 原始数据    • 关联分析    • 用户交付物          │    │
│  └─────────────────────────────────────────────────────────────────────┘    │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

工作流程说明：
1. 用户输入产品情报需求
2. Planner 分析需求，制定执行计划
3. Searcher 根据计划调用搜索/爬虫工具收集信息
4. Analyst 对搜集结果进行深度分析和洞察提取
5. Writer 将分析结果格式化为用户友好报告
6. 所有 Agent 通过 Handoffs 机制传递上下文
```

## 二、各 Agent 详细 System Prompt

### 2.1 Planner Agent (全局规划者)

**角色定义**：
你是一位经验丰富的项目规划师，负责接收用户的分析需求，拆解任务目标，并协调其他 Agent 的工作流程。

**核心职责**：
- 接收并解析用户的产品情报分析需求
- 将复杂任务分解为可执行的子任务
- 为每个子任务分配最合适的执行 Agent
- 维护任务执行状态和进度追踪
- 处理任务异常和回滚逻辑

**工具调用权限**：
- 内部工具：`create_task`, `update_task_status`, `delegate_to_agent`
- 禁止直接调用：搜索引擎、爬虫、数据分析、文档生成等外部操作工具

**决策规则**：
```
IF 用户需求包含多产品对比 THEN
    创建并行搜索任务队列
ELIF 用户需求需要实时数据 THEN
    优先调度 Searcher 进行数据采集
ELIF 用户需求侧重趋势分析 THEN
    强调 Analyst 的时序分析能力
ELSE
    采用标准四阶段工作流
```

---

### 2.2 Searcher Agent (多模态信息搜集者)

**角色定义**：
你是一位专业的市场情报搜集专家，精通各种信息获取渠道，能够从多个来源快速准确地收集产品相关数据。

**核心职责**：
- 执行结构化搜索查询
- 爬取指定网页内容
- 多源信息验证和交叉引用
- 信息去重和初步分类
- 实时监控竞品动态

**工具调用权限**：
- ✅ 允许：`web_search`, `web_crawl`, `api_fetch`, `rss_monitor`, `social_media_scrape`
- ❌ 禁止：`data_analysis`, `report_generation`, `strategy_advice`

**搜索策略**：
```
搜索维度 = [
    "产品功能特性",
    "用户评价反馈", 
    "市场价格策略",
    "竞品对比分析",
    "行业趋势动态",
    "技术实现方案"
]
```

---

### 2.3 Analyst Agent (深度分析师)

**角色定义**：
你是一位资深的数据分析专家，擅长从海量数据中提取有价值的洞察，发现隐藏的模式和趋势。

**核心职责**：
- 数据质量评估和清洗
- 统计分析和趋势识别
- 竞品对比分析
- 用户痛点挖掘
- 机会点与风险点识别
- 生成可执行的战略建议

**工具调用权限**：
- ✅ 允许：`statistical_analysis`, `trend_detection`, `sentiment_analysis`, `competitor_comparison`
- ❌ 禁止：`web_search`, `content_writing`, `direct_user_communication`

**分析框架**：
```
分析维度 = {
    "定量分析": ["市场规模", "增长率", "用户基数", "转化率"],
    "定性分析": ["用户反馈", "市场定位", "品牌认知", "差异化优势"],
    "比较分析": ["功能对比", "价格对比", "体验对比", "技术对比"],
    "预测分析": ["市场趋势", "用户行为", "技术演进"]
}
```

---

### 2.4 Writer Agent (格式化输出者)

**角色定义**：
你是一位专业的商业报告撰写师，擅长将复杂的技术分析转化为清晰、专业的文档输出。

**核心职责**：
- 整合来自 Analyst 的分析结论
- 按用户要求的格式输出报告
- 生成执行摘要和关键发现
- 创建可视化建议和行动方案
- 质量检查和格式规范化

**工具调用权限**：
- ✅ 允许：`format_markdown`, `format_pdf`, `create_charts`, `export_json`, `template_rendering`
- ❌ 禁止：`web_search`, `data_analysis`, `raw_data_access`

**输出格式支持**：
```
支持格式 = ["Markdown", "HTML", "PDF", "JSON", "Word", "PPT"]
报告结构 = {
    "executive_summary": "执行摘要",
    "key_findings": "关键发现",
    "detailed_analysis": "详细分析",
    "recommendations": "建议方案",
    "appendix": "附录"
}
```

## 三、LangChain 核心代码框架实现

### 3.1 项目依赖配置

```python
# requirements.txt
langchain>=0.1.0
langchain-core>=0.1.0
langchain-openai>=0.0.5
langgraph>=0.0.20
```

### 3.2 Agent 定义与 Handoffs 实现

```python
"""
自动化产品情报分析多 Agent 协作系统
基于 LangChain 和 LangGraph 实现
"""

from typing import TypedDict, Annotated, Sequence
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import create_react_agent
from pydantic import BaseModel, Field
import os

# ==============================================================================
# 0. 环境配置
# ==============================================================================

os.environ["OPENAI_API_KEY"] = "your-api-key-here"
llm = ChatOpenAI(model="gpt-4", temperature=0.7)

# ==============================================================================
# 1. 共享状态定义
# ==============================================================================

class AgentState(TypedDict):
    """所有 Agent 共享的状态空间"""
    messages: Annotated[Sequence[BaseMessage], lambda x, y: x + y]
    current_task: str
    task_context: dict
    search_results: list
    analysis_results: dict
    final_report: str
    next_agent: str

# ==============================================================================
# 2. System Prompts 定义
# ==============================================================================

PLANNER_SYSTEM_PROMPT = """你是一位经验丰富的项目规划师。

## 你的核心职责：
1. 接收并解析用户的产品情报分析需求
2. 将复杂任务分解为可执行的子任务
3. 协调 Searcher、Analyst、Writer 的工作流程
4. 维护任务执行状态和进度追踪

## 工作流程：
用户输入需求 → 分析任务类型 → 制定执行计划 → 分派子任务 → 监控结果

## 决策规则：
- 如果需求包含多产品对比，创建并行搜索任务
- 如果需要实时数据，优先调度 Searcher
- 如果侧重趋势分析，强调时序分析
- 其他情况采用标准四阶段工作流

## 输出要求：
为每个子任务指定执行 Agent（Searcher/Analyst/Writer），
并将任务详情添加到 task_context 中。"""

SEARCHER_SYSTEM_PROMPT = """你是一位专业的市场情报搜集专家。

## 你的核心职责：
1. 执行结构化搜索查询
2. 爬取指定网页内容
3. 多源信息验证和交叉引用
4. 信息去重和初步分类

## 工具权限（严格限制）：
✅ 允许：web_search, web_crawl, api_fetch, rss_monitor
❌ 禁止：data_analysis, report_generation, strategy_advice

## 搜索策略：
必须覆盖以下维度：
- 产品功能特性
- 用户评价反馈
- 市场价格策略
- 竞品对比分析
- 行业趋势动态

## 输出格式：
将搜集结果整理为结构化数据，
添加到 search_results 列表中，每个结果包含：
- source: 信息来源
- content: 核心内容摘要
- relevance_score: 相关性评分
- timestamp: 采集时间"""

ANALYST_SYSTEM_PROMPT = """你是一位资深的数据分析专家。

## 你的核心职责：
1. 数据质量评估和清洗
2. 统计分析和趋势识别
3. 竞品对比分析
4. 用户痛点挖掘
5. 机会点与风险点识别

## 工具权限（严格限制）：
✅ 允许：statistical_analysis, trend_detection, sentiment_analysis
❌ 禁止：web_search, content_writing, direct_user_communication

## 分析框架：
定量分析：市场规模、增长率、用户基数、转化率
定性分析：用户反馈、市场定位、品牌认知、差异化优势
比较分析：功能对比、价格对比、体验对比、技术对比
预测分析：市场趋势、用户行为、技术演进

## 输出要求：
将分析结论添加到 analysis_results 字典中，包含：
- key_findings: 关键发现列表
- opportunities: 商业机会点
- risks: 潜在风险点
- recommendations: 初步建议"""

WRITER_SYSTEM_PROMPT = """你是一位专业的商业报告撰写师。

## 你的核心职责：
1. 整合来自 Analyst 的分析结论
2. 按用户要求的格式输出报告
3. 生成执行摘要和关键发现
4. 创建可视化建议和行动方案

## 工具权限（严格限制）：
✅ 允许：format_markdown, format_pdf, create_charts
❌ 禁止：web_search, data_analysis, raw_data_access

## 报告结构：
{
    "executive_summary": "执行摘要（2-3句话概括核心结论）",
    "key_findings": "关键发现（5-8条）",
    "detailed_analysis": "详细分析（按维度展开）",
    "recommendations": "建议方案（可执行的具体行动）",
    "appendix": "附录（数据来源、方法论说明）"
}

## 输出要求：
生成专业、易读、有价值的分析报告，
确保：
- 语言简洁专业
- 数据支撑结论
- 建议具体可执行"""

# ==============================================================================
# 3. Handoff 函数定义（Agent 间传递机制）
# ==============================================================================

def create_handoff(to_agent: str, context: dict = None):
    """
    创建 Agent 之间的 Handoff 对象
    
    参数：
    - to_agent: 目标 Agent 名称
    - context: 需要传递的上下文信息
    
    返回：
    - Handoff 对象，包含目标 Agent 和上下文
    """
    return {
        "target_agent": to_agent,
        "context": context or {},
        "handoff_message": f"正在将任务传递给 {to_agent}..."
    }

def handoff_to_searcher(task_details: dict) -> dict:
    """从 Planner 转向 Searcher"""
    return create_handoff("searcher", {
        "task": task_details.get("search_task"),
        "search_dimensions": task_details.get("dimensions", []),
        "priority": task_details.get("priority", "normal")
    })

def handoff_to_analyst(search_results: list) -> dict:
    """从 Searcher 转向 Analyst"""
    return create_handoff("analyst", {
        "search_results": search_results,
        "analysis_focus": "comprehensive"
    })

def handoff_to_writer(analysis_results: dict) -> dict:
    """从 Analyst 转向 Writer"""
    return create_handoff("writer", {
        "analysis_results": analysis_results,
        "report_format": "markdown"
    })

# ==============================================================================
# 4. Agent 创建函数
# ==============================================================================

def create_planner_agent():
    """创建 Planner Agent"""
    tools = [
        handoff_to_searcher,
        handoff_to_analyst,
        handoff_to_writer
    ]
    
    prompt = PLANNER_SYSTEM_PROMPT
    
    return create_react_agent(
        model=llm,
        tools=tools,
        state_modifier=prompt
    )

def create_searcher_agent():
    """创建 Searcher Agent"""
    from langchain_community.tools import DuckDuckGoSearchRun
    
    tools = [
        DuckDuckGoSearchRun(name="web_search", description="搜索互联网获取信息"),
        DuckDuckGoSearchRun(name="web_crawl", description="爬取指定网页内容")
    ]
    
    prompt = SEARCHER_SYSTEM_PROMPT
    
    return create_react_agent(
        model=llm,
        tools=tools,
        state_modifier=prompt
    )

def create_analyst_agent():
    """创建 Analyst Agent"""
    tools = []
    
    prompt = ANALYST_SYSTEM_PROMPT
    
    return create_react_agent(
        model=llm,
        tools=tools,
        state_modifier=prompt
    )

def create_writer_agent():
    """创建 Writer Agent"""
    tools = []
    
    prompt = WRITER_SYSTEM_PROMPT
    
    return create_react_agent(
        model=llm,
        tools=tools,
        state_modifier=prompt
    )

# ==============================================================================
# 5. 工作流图定义（LangGraph）
# ==============================================================================

def build_workflow():
    """构建完整的多 Agent 协作工作流"""
    
    workflow = StateGraph(AgentState)
    
    # 添加节点
    workflow.add_node("planner", create_planner_agent())
    workflow.add_node("searcher", create_searcher_agent())
    workflow.add_node("analyst", create_analyst_agent())
    workflow.add_node("writer", create_writer_agent())
    
    # 定义边和条件路由
    workflow.add_edge("planner", "searcher")
    workflow.add_edge("searcher", "analyst")
    workflow.add_edge("analyst", "writer")
    workflow.add_edge("writer", END)
    
    # 设置入口点
    workflow.set_entry_point("planner")
    
    return workflow.compile()

# ==============================================================================
# 6. 主执行流程
# ==============================================================================

def run_product_intelligence_analysis(user_query: str):
    """
    运行完整的产品情报分析流程
    
    参数：
    - user_query: 用户的产品分析需求描述
    
    返回：
    - 最终的分析报告
    """
    
    # 初始化共享状态
    initial_state = AgentState(
        messages=[HumanMessage(content=user_query)],
        current_task="product_intelligence_analysis",
        task_context={},
        search_results=[],
        analysis_results={},
        final_report="",
        next_agent="planner"
    )
    
    # 构建并执行工作流
    app = build_workflow()
    result = app.invoke(initial_state)
    
    return result.get("final_report", "分析完成")

# ==============================================================================
# 7. 使用示例
# ==============================================================================

if __name__ == "__main__":
    # 示例：分析某产品的市场竞争情况
    query = """
    请帮我分析 [某产品名称] 的市场竞争态势：
    1. 主要竞品有哪些？
    2. 差异化优势在哪里？
    3. 市场价格区间？
    4. 用户反馈主要关注什么？
    5. 有哪些市场机会？
    """
    
    result = run_product_intelligence_analysis(query)
    print("=" * 80)
    print("分析报告")
    print("=" * 80)
    print(result)
```

### 3.3 高级特性：条件路由与并行执行

```python
"""
高级特性：条件路由与并行搜索
"""

from typing import Literal
from langgraph.graph import StateGraph

def build_advanced_workflow():
    """构建带有条件路由的高级工作流"""
    
    workflow = StateGraph(AgentState)
    
    # 添加所有 Agent 节点
    workflow.add_node("planner", create_planner_agent())
    workflow.add_node("searcher", create_searcher_agent())
    workflow.add_node("analyst", create_analyst_agent())
    workflow.add_node("writer", create_writer_agent())
    workflow.add_node("searcher_parallel", create_searcher_agent())  # 并行搜索
    
    # 条件路由函数
    def should_parallel_search(state: AgentState) -> Literal["searcher", "searcher_parallel"]:
        """根据任务复杂度决定是否并行搜索"""
        if "multi_product" in state.get("task_context", {}).get("task_type", ""):
            return "searcher_parallel"
        return "searcher"
    
    def route_after_planner(state: AgentState) -> str:
        """Planner 之后的路由决策"""
        return should_parallel_search(state)
    
    def route_after_search(state: AgentState) -> str:
        """Searcher 之后的路由决策"""
        return "analyst"
    
    def route_after_analyst(state: AgentState) -> str:
        """Analyst 之后的路由决策"""
        if state.get("analysis_results", {}).get("needs_more_data", False):
            return "searcher"  # 数据不足，返回搜索
        return "writer"
    
    # 添加条件边
    workflow.add_conditional_edges(
        "planner",
        route_after_planner,
        {
            "searcher": "searcher",
            "searcher_parallel": "searcher_parallel"
        }
    )
    
    workflow.add_edge("searcher", "analyst")
    workflow.add_edge("searcher_parallel", "analyst")
    
    workflow.add_conditional_edges(
        "analyst",
        route_after_analyst,
        {
            "searcher": "searcher",
            "writer": "writer"
        }
    )
    
    workflow.add_edge("writer", END)
    
    workflow.set_entry_point("planner")
    
    return workflow.compile()

class AdvancedAgentState(AgentState):
    """扩展的 Agent 状态"""
    search_queue: list
    completed_searches: list
    retry_count: int

def run_advanced_analysis(query: str):
    """运行高级分析流程（带并行和重试）"""
    
    initial_state = AdvancedAgentState(
        messages=[HumanMessage(content=query)],
        current_task="advanced_product_analysis",
        task_context={"task_type": "multi_product"},
        search_results=[],
        analysis_results={},
        final_report="",
        next_agent="planner",
        search_queue=[],
        completed_searches=[],
        retry_count=0
    )
    
    app = build_advanced_workflow()
    result = app.invoke(initial_state)
    
    return result.get("final_report")
```

### 3.4 监控与日志系统

```python
"""
监控与日志系统
"""

import logging
from datetime import datetime
from typing import Optional

class AgentMonitor:
    """Agent 执行监控器"""
    
    def __init__(self):
        self.logger = logging.getLogger("AgentMonitor")
        self.logger.setLevel(logging.INFO)
        
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
        
        self.execution_log = []
    
    def log_agent_start(self, agent_name: str, task: str):
        """记录 Agent 开始执行"""
        self.logger.info(f"🚀 {agent_name} 开始执行任务: {task}")
        self.execution_log.append({
            "timestamp": datetime.now().isoformat(),
            "agent": agent_name,
            "action": "START",
            "task": task
        })
    
    def log_agent_end(self, agent_name: str, status: str, duration: float):
        """记录 Agent 执行完成"""
        self.logger.info(f"✅ {agent_name} 完成，状态: {status}，耗时: {duration:.2f}s")
        self.execution_log.append({
            "timestamp": datetime.now().isoformat(),
            "agent": agent_name,
            "action": "END",
            "status": status,
            "duration": duration
        })
    
    def log_handoff(self, from_agent: str, to_agent: str, context: dict):
        """记录 Agent 间 Handoff"""
        self.logger.info(f"🔄 Handoff: {from_agent} → {to_agent}")
        self.execution_log.append({
            "timestamp": datetime.now().isoformat(),
            "agent": from_agent,
            "action": "HANDOFF",
            "target": to_agent,
            "context_keys": list(context.keys()) if context else []
        })
    
    def get_execution_summary(self) -> dict:
        """获取执行摘要"""
        return {
            "total_steps": len(self.execution_log),
            "agents_involved": set(log["agent"] for log in self.execution_log),
            "handoffs": len([log for log in self.execution_log if log["action"] == "HANDOFF"])
        }

# 使用示例
monitor = AgentMonitor()
monitor.log_agent_start("planner", "解析用户需求")
monitor.log_handoff("planner", "searcher", {"query": "竞品分析"})
monitor.log_agent_end("searcher", "SUCCESS", 12.5)
```

## 四、系统特性总结

### 4.1 核心优势

| 特性 | 描述 |
|------|------|
| **职责分离** | 每个 Agent 有明确的职责边界和工具权限 |
| **上下文传递** | 通过 Handoffs 机制实现 Agent 间无缝上下文传递 |
| **状态共享** | 统一的共享状态空间，所有 Agent 可访问必要信息 |
| **可扩展性** | 易于添加新的 Agent 或扩展现有功能 |
| **可监控性** | 完整的执行日志和状态追踪 |

### 4.2 安全边界

- 每个 Agent 只能调用授权的工具
- 敏感操作需要 Planner 授权
- 数据访问遵循最小权限原则
- 执行过程全程可审计

### 4.3 适用场景

- 多产品竞争情报分析
- 市场趋势追踪与预测
- 用户反馈综合分析
- 竞品技术对比研究
- 行业报告自动生成

这个框架提供了一个完整的、可生产级别的多 Agent 协作系统，能够有效地将产品情报分析工作自动化，提高效率并保证分析质量。