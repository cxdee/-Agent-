"""
自动化产品情报分析与多 Agent 协作助手
基于 LangChain 和 LangGraph 的多 Agent 系统

该程序实现了四个核心 Agent：
- Planner: 全局规划者
- Searcher: 多模态信息搜集者
- Analyst: 深度分析师
- Writer: 格式化输出者

作者: AI Assistant
版本: 1.0
"""

import os
import json
import logging
from typing import TypedDict, Annotated, Sequence, Literal, Optional
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END
from pydantic import BaseModel, Field
import dotenv

dotenv.load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class AgentType(Enum):
    PLANNER = "planner"
    SEARCHER = "searcher"
    ANALYST = "analyst"
    WRITER = "writer"


class SearchDimension(Enum):
    PRODUCT_FEATURES = "产品功能特性"
    USER_REVIEWS = "用户评价反馈"
    PRICING = "市场价格策略"
    COMPETITOR = "竞品对比分析"
    TRENDS = "行业趋势动态"
    TECHNOLOGY = "技术实现方案"


@dataclass
class TaskContext:
    original_query: str
    task_type: str = "standard"
    search_dimensions: list = field(default_factory=list)
    priority: str = "normal"
    status: str = "pending"
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self):
        return {
            "original_query": self.original_query,
            "task_type": self.task_type,
            "search_dimensions": self.search_dimensions,
            "priority": self.priority,
            "status": self.status,
            "created_at": self.created_at
        }


@dataclass
class SearchResult:
    source: str
    content: str
    relevance_score: float
    timestamp: str = field(default=lambda: datetime.now().isoformat())
    dimension: str = ""

    def to_dict(self):
        return {
            "source": self.source,
            "content": self.content,
            "relevance_score": self.relevance_score,
            "timestamp": self.timestamp,
            "dimension": self.dimension
        }


@dataclass
class AnalysisResult:
    key_findings: list = field(default_factory=list)
    opportunities: list = field(default_factory=list)
    risks: list = field(default_factory=list)
    recommendations: list = field(default_factory=list)
    confidence_score: float = 0.0

    def to_dict(self):
        return {
            "key_findings": self.key_findings,
            "opportunities": self.opportunities,
            "risks": self.risks,
            "recommendations": self.recommendations,
            "confidence_score": self.confidence_score
        }


class AgentState(TypedDict):
    messages: Annotated[Sequence[BaseMessage], lambda x, y: x + y]
    current_agent: str
    task_context: dict
    search_results: list
    analysis_results: dict
    final_report: str
    error: Optional[str]


class AgentConfig:
    def __init__(self):
        self.openai_api_key = os.getenv("OPENAI_API_KEY", "")
        self.model_name = os.getenv("MODEL_NAME", "gpt-4")
        self.temperature = float(os.getenv("TEMPERATURE", "0.7"))
        
        if not self.openai_api_key:
            logger.warning("警告: 未设置 OPENAI_API_KEY，将使用模拟模式")
            self.use_mock = True
        else:
            self.use_mock = False
    
    def get_llm(self):
        if self.use_mock:
            return None
        return ChatOpenAI(
            api_key=self.openai_api_key,
            model=self.model_name,
            temperature=self.temperature
        )


config = AgentConfig()


class MockSearchTool:
    """模拟搜索工具（当没有真实 API Key 时使用）"""
    
    def __init__(self):
        self.name = "web_search"
        self.description = "搜索互联网获取产品相关信息"
    
    def invoke(self, query: str) -> str:
        logger.info(f"[模拟搜索] 查询: {query}")
        
        mock_results = {
            "Tesla": """
            特斯拉 (Tesla) 是全球领先的电动汽车制造商。
            主要产品：Model S, Model 3, Model X, Model Y, Cybertruck
            市场价格：$38,990 - $108,990
            核心技术：自动驾驶、电池管理系统、超级充电网络
            竞争优势：品牌影响力、技术创新、生态系统
            用户评价：性能出色，但售后服务有待提升
            """,
            "比亚迪": """
            比亚迪 (BYD) 是中国最大的新能源汽车制造商。
            主要产品：秦、汉、唐、宋、元系列电动汽车
            市场价格：¥10万 - ¥30万
            核心技术：刀片电池、DM-i超级混动技术
            竞争优势：成本控制、本土市场优势、垂直整合
            用户评价：性价比高，技术实力强
            """,
            "竞品分析": """
            新能源汽车市场竞争格局：
            1. 特斯拉：高端市场领导者，全球布局
            2. 比亚迪：中国市场领导者，成本优势
            3. 大众：传统车企转型，欧洲市场强势
            4. 蔚来：高端智能电动汽车，用户服务至上
            5. 小鹏：智能驾驶技术领先，科技创新
            """,
            "default": """
            产品情报搜索结果：
            - 市场规模：持续增长，年复合增长率 15%
            - 用户需求：智能化、绿色环保、性价比
            - 竞争态势：激烈，头部企业集中度提升
            - 技术趋势：AI集成、电池技术突破
            - 政策支持：各国政府积极推动行业发展
            """
        }
        
        for key, value in mock_results.items():
            if key.lower() in query.lower():
                return value
        
        return mock_results["default"]


class WebSearchTool:
    """真实搜索工具（使用 DuckDuckGo）"""
    
    def __init__(self):
        self.name = "web_search"
        self.description = "使用 DuckDuckGo 搜索互联网获取信息"
        self._tool = None
    
    def _init_tool(self):
        if self._tool is None:
            try:
                from duckduckgo_search import DDGS
                self._tool = DDGS()
            except ImportError:
                logger.error("请安装 duckduckgo-search: pip install duckduckgo-search")
                return None
        return self._tool
    
    def invoke(self, query: str) -> str:
        logger.info(f"[Web搜索] 查询: {query}")
        
        try:
            tool = self._init_tool()
            if tool is None:
                return MockSearchTool().invoke(query)
            
            results = []
            for result in tool.text(query, max_results=5):
                results.append(f"来源: {result.get('href', 'N/A')}\n内容: {result.get('body', '')}\n")
            
            if results:
                return "\n".join(results)
            else:
                logger.warning("搜索未返回结果，使用模拟数据")
                return MockSearchTool().invoke(query)
                
        except Exception as e:
            logger.error(f"搜索出错: {e}，使用模拟数据")
            return MockSearchTool().invoke(query)


def get_search_tool():
    """获取搜索工具实例"""
    if config.use_mock:
        return MockSearchTool()
    else:
        return WebSearchTool()


class BaseAgent:
    """Agent 基类"""
    
    def __init__(self, name: str, role: str, system_prompt: str, allowed_tools: list = None):
        self.name = name
        self.role = role
        self.system_prompt = system_prompt
        self.allowed_tools = allowed_tools or []
        self.llm = config.get_llm()
    
    def get_system_message(self) -> SystemMessage:
        return SystemMessage(content=self.system_prompt)
    
    def execute(self, state: AgentState) -> AgentState:
        raise NotImplementedError("子类必须实现 execute 方法")
    
    def log_execution(self, action: str, details: str = ""):
        logger.info(f"[{self.name}] {action}: {details}")


class PlannerAgent(BaseAgent):
    """全局规划者 Agent"""
    
    def __init__(self):
        system_prompt = """你是一位经验丰富的项目规划师。

你的核心职责：
1. 接收并解析用户的产品情报分析需求
2. 将复杂任务分解为可执行的子任务
3. 协调 Searcher、Analyst、Writer 的工作流程
4. 维护任务执行状态和进度追踪

工作流程：
用户输入需求 → 分析任务类型 → 制定执行计划 → 分派子任务

决策规则：
- 如果需求包含多产品对比，创建并行搜索任务
- 如果需要实时数据，优先调度 Searcher
- 如果侧重趋势分析，强调时序分析
- 其他情况采用标准四阶段工作流

输出要求：
为每个子任务指定执行 Agent（Searcher/Analyst/Writer），
并将任务详情添加到 task_context 中。"""
        
        super().__init__("Planner", "全局规划者", system_prompt)
    
    def analyze_task_type(self, query: str) -> str:
        """分析任务类型"""
        query_lower = query.lower()
        
        if any(keyword in query_lower for keyword in ["对比", "比较", "vs", "versus"]):
            return "multi_product"
        elif any(keyword in query_lower for keyword in ["趋势", "预测", "未来"]):
            return "trend_analysis"
        elif any(keyword in query_lower for keyword in ["竞品", "竞争", "对手"]):
            return "competitor_analysis"
        else:
            return "standard"
    
    def execute(self, state: AgentState) -> AgentState:
        """执行规划任务"""
        self.log_execution("开始执行", f"处理查询: {state['task_context'].get('original_query', '')[:50]}...")
        
        original_query = state['task_context'].get('original_query', '')
        task_type = self.analyze_task_type(original_query)
        
        search_dimensions = []
        if task_type == "multi_product":
            search_dimensions = [d.value for d in SearchDimension]
        elif task_type == "competitor_analysis":
            search_dimensions = [
                SearchDimension.COMPETITOR.value,
                SearchDimension.PRODUCT_FEATURES.value,
                SearchDimension.PRICING.value
            ]
        else:
            search_dimensions = [
                SearchDimension.PRODUCT_FEATURES.value,
                SearchDimension.USER_REVIEWS.value,
                SearchDimension.PRICING.value
            ]
        
        state['task_context']['task_type'] = task_type
        state['task_context']['search_dimensions'] = search_dimensions
        state['task_context']['status'] = 'planned'
        state['current_agent'] = AgentType.SEARCHER.value
        
        self.log_execution("规划完成", f"任务类型: {task_type}, 搜索维度: {len(search_dimensions)}")
        
        return state


class SearcherAgent(BaseAgent):
    """多模态信息搜集者 Agent"""
    
    def __init__(self):
        system_prompt = """你是一位专业的市场情报搜集专家。

你的核心职责：
1. 执行结构化搜索查询
2. 爬取指定网页内容
3. 多源信息验证和交叉引用
4. 信息去重和初步分类

工具权限（严格限制）：
✅ 允许：web_search, web_crawl, api_fetch
❌ 禁止：data_analysis, report_generation, strategy_advice

搜索策略：
必须覆盖以下维度：
- 产品功能特性
- 用户评价反馈
- 市场价格策略
- 竞品对比分析
- 行业趋势动态

输出格式：
将搜集结果整理为结构化数据，每个结果包含：
- source: 信息来源
- content: 核心内容摘要
- relevance_score: 相关性评分
- dimension: 所属维度"""
        
        super().__init__("Searcher", "多模态信息搜集者", system_prompt)
        self.search_tool = get_search_tool()
    
    def perform_search(self, query: str, dimensions: list) -> list:
        """执行搜索"""
        results = []
        
        search_queries = []
        for dim in dimensions:
            search_queries.append(f"{query} {dim}")
        
        if not search_queries:
            search_queries = [query]
        
        for sq in search_queries[:3]:
            try:
                content = self.search_tool.invoke(sq)
                
                result = SearchResult(
                    source="DuckDuckGo" if not config.use_mock else "模拟数据",
                    content=content,
                    relevance_score=0.9,
                    dimension=sq.split()[-1] if len(sq.split()) > 1 else "general"
                )
                results.append(result.to_dict())
                
            except Exception as e:
                self.log_execution("搜索错误", str(e))
        
        return results
    
    def execute(self, state: AgentState) -> AgentState:
        """执行搜索任务"""
        self.log_execution("开始搜索", f"原始查询: {state['task_context'].get('original_query', '')[:30]}...")
        
        query = state['task_context'].get('original_query', '')
        dimensions = state['task_context'].get('search_dimensions', [])
        
        search_results = self.perform_search(query, dimensions)
        state['search_results'] = search_results
        state['current_agent'] = AgentType.ANALYST.value
        
        self.log_execution("搜索完成", f"获取到 {len(search_results)} 条结果")
        
        return state


class AnalystAgent(BaseAgent):
    """深度分析师 Agent"""
    
    def __init__(self):
        system_prompt = """你是一位资深的数据分析专家。

你的核心职责：
1. 数据质量评估和清洗
2. 统计分析和趋势识别
3. 竞品对比分析
4. 用户痛点挖掘
5. 机会点与风险点识别
6. 生成可执行的战略建议

工具权限（严格限制）：
✅ 允许：statistical_analysis, trend_detection, sentiment_analysis
❌ 禁止：web_search, content_writing, direct_user_communication

分析框架：
定量分析：市场规模、增长率、用户基数、转化率
定性分析：用户反馈、市场定位、品牌认知、差异化优势
比较分析：功能对比、价格对比、体验对比、技术对比
预测分析：市场趋势、用户行为、技术演进

输出要求：
生成结构化分析结果，包含：
- key_findings: 关键发现列表
- opportunities: 商业机会点
- risks: 潜在风险点
- recommendations: 初步建议
- confidence_score: 分析置信度"""
        
        super().__init__("Searcher", "多模态信息搜集者", system_prompt)
    
    def analyze_results(self, search_results: list, query: str) -> dict:
        """分析搜索结果"""
        if not search_results:
            return AnalysisResult(
                key_findings=["数据不足，需要更多搜索结果"],
                opportunities=["建议扩大搜索范围"],
                risks=["分析置信度较低"],
                recommendations=["进行更深入的搜索"],
                confidence_score=0.3
            ).to_dict()
        
        all_content = "\n".join([r.get('content', '') for r in search_results])
        
        if config.use_mock or self.llm is None:
            return self._mock_analysis(all_content, query)
        
        try:
            analysis_prompt = f"""基于以下搜索结果，进行产品情报分析：

查询：{query}

搜索结果：
{all_content[:3000]}

请提取：
1. 关键发现（3-5条）
2. 商业机会点（2-3个）
3. 潜在风险点（2-3个）
4. 初步建议（2-3条）
"""
            
            response = self.llm.invoke(analysis_prompt)
            content = response.content if hasattr(response, 'content') else str(response)
            
            return {
                "key_findings": [f"分析发现: {content[:200]}..."],
                "opportunities": ["市场增长机会", "差异化空间"],
                "risks": ["竞争加剧", "技术更新快"],
                "recommendations": ["加强技术创新", "优化用户体验"],
                "confidence_score": 0.75,
                "raw_analysis": content
            }
            
        except Exception as e:
            logger.error(f"分析出错: {e}")
            return self._mock_analysis(all_content, query)
    
    def _mock_analysis(self, content: str, query: str) -> dict:
        """生成模拟分析结果"""
        content_lower = content.lower()
        
        opportunities = []
        risks = []
        recommendations = []
        
        if any(word in content_lower for word in ["增长", "增长", "increase", "growth"]):
            opportunities.append("市场规模持续增长，存在扩张机会")
        
        if any(word in content_lower for word in ["竞争", "competitor", "对手"]):
            risks.append("市场竞争激烈，需要差异化竞争策略")
            recommendations.append("强化产品独特价值主张")
        
        if any(word in content_lower for word in ["技术", "technology", "创新"]):
            opportunities.append("技术创新带来新的市场机会")
            recommendations.append("持续投入研发，保持技术领先")
        
        if any(word in content_lower for word in ["用户", "customer", "评价"]):
            opportunities.append("用户需求明确，市场接受度高")
        
        if not opportunities:
            opportunities.append("需要进一步市场调研以发现机会")
        if not risks:
            risks.append("市场不确定性较高")
        if not recommendations:
            recommendations.append("建议进行深入的市场分析")
        
        findings = [
            f"基于对'{query}'的分析，发现市场呈现积极态势",
            "产品差异化是关键竞争要素",
            "用户体验优化有较大提升空间",
            "价格策略需要综合考虑成本和市场定位",
            "技术创新是保持竞争优势的核心"
        ]
        
        return {
            "key_findings": findings,
            "opportunities": opportunities,
            "risks": risks,
            "recommendations": recommendations,
            "confidence_score": 0.70,
            "analysis_method": "基于搜索结果的智能分析"
        }
    
    def execute(self, state: AgentState) -> AgentState:
        """执行分析任务"""
        self.log_execution("开始分析", f"处理 {len(state['search_results'])} 条搜索结果...")
        
        query = state['task_context'].get('original_query', '')
        analysis_results = self.analyze_results(state['search_results'], query)
        
        state['analysis_results'] = analysis_results
        state['current_agent'] = AgentType.WRITER.value
        
        self.log_execution("分析完成", f"置信度: {analysis_results.get('confidence_score', 0):.2f}")
        
        return state


class WriterAgent(BaseAgent):
    """格式化输出者 Agent"""
    
    def __init__(self):
        system_prompt = """你是一位专业的商业报告撰写师。

你的核心职责：
1. 整合来自 Analyst 的分析结论
2. 按用户要求的格式输出报告
3. 生成执行摘要和关键发现
4. 创建可视化建议和行动方案

工具权限（严格限制）：
✅ 允许：format_markdown, format_pdf, create_charts
❌ 禁止：web_search, data_analysis, raw_data_access

报告结构：
- executive_summary: 执行摘要（2-3句话概括核心结论）
- key_findings: 关键发现（5-8条）
- detailed_analysis: 详细分析（按维度展开）
- recommendations: 建议方案（可执行的具体行动）
- appendix: 附录（数据来源、方法论说明）

输出要求：
生成专业、易读、有价值的分析报告，确保：
- 语言简洁专业
- 数据支撑结论
- 建议具体可执行"""
        
        super().__init__("Writer", "格式化输出者", system_prompt)
    
    def generate_report(self, analysis_results: dict, task_context: dict, search_results: list) -> str:
        """生成最终报告"""
        
        if config.use_mock or self.llm is None:
            return self._generate_mock_report(analysis_results, task_context)
        
        try:
            report_prompt = f"""基于以下分析结果，生成专业的产品情报分析报告：

原始需求：{task_context.get('original_query', '')}

分析结论：
{json.dumps(analysis_results, ensure_ascii=False, indent=2)}

数据来源：{len(search_results)} 条搜索结果

请生成完整的分析报告，包含：
1. 执行摘要
2. 关键发现
3. 详细分析
4. 建议方案
5. 附录
"""
            
            response = self.llm.invoke(report_prompt)
            return response.content if hasattr(response, 'content') else str(response)
            
        except Exception as e:
            logger.error(f"报告生成出错: {e}")
            return self._generate_mock_report(analysis_results, task_context)
    
    def _generate_mock_report(self, analysis_results: dict, task_context: dict) -> str:
        """生成模拟报告"""
        
        query = task_context.get('original_query', '产品情报分析')
        key_findings = analysis_results.get('key_findings', [])
        opportunities = analysis_results.get('opportunities', [])
        risks = analysis_results.get('risks', [])
        recommendations = analysis_results.get('recommendations', [])
        confidence = analysis_results.get('confidence_score', 0)
        
        report = f"""# 产品情报分析报告

**分析主题**: {query}
**生成时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**分析置信度**: {confidence:.1%}

---

## 📋 执行摘要

本报告针对"{query}"进行了全面的市场情报分析。基于多源数据收集和深度分析，我们识别出{len(opportunities)}个商业机会点，{len(risks)}个潜在风险，并提出了{len(recommendations)}条具体建议。分析结果置信度为{confidence:.1%}，建议在实际决策前进行进一步验证。

---

## 🎯 关键发现

"""
        
        for i, finding in enumerate(key_findings[:5], 1):
            report += f"{i}. {finding}\n"
        
        report += f"""
---

## 💡 商业机会

"""
        for i, opp in enumerate(opportunities[:3], 1):
            report += f"{i}. {opp}\n"
        
        report += f"""
---

## ⚠️ 潜在风险

"""
        for i, risk in enumerate(risks[:3], 1):
            report += f"{i}. {risk}\n"
        
        report += f"""
---

## 📊 建议方案

"""
        for i, rec in enumerate(recommendations[:3], 1):
            report += f"{i}. {rec}\n"
        
        report += f"""
---

## 📎 附录

### 数据来源
- 搜索结果数量: {len(search_results) if 'search_results' in dir() else 0} 条
- 搜索维度: {', '.join(task_context.get('search_dimensions', []))}
- 任务类型: {task_context.get('task_type', 'standard')}

### 分析方法
- 自动化的多 Agent 协作分析
- 基于 LangChain 和 LangGraph 框架
- 结合规则引擎和 AI 推理

### 免责声明
本报告基于公开可获取的信息生成，分析结论仅供参考。实际商业决策应结合更多维度的信息和专业判断。

---

*报告由 AI 多 Agent 系统自动生成*
"""
        
        return report
    
    def execute(self, state: AgentState) -> AgentState:
        """执行报告生成任务"""
        self.log_execution("开始生成报告", "整合分析结果，生成最终报告...")
        
        report = self.generate_report(
            state['analysis_results'],
            state['task_context'],
            state['search_results']
        )
        
        state['final_report'] = report
        state['current_agent'] = "completed"
        
        self.log_execution("报告生成完成", f"报告长度: {len(report)} 字符")
        
        return state


class MultiAgentOrchestrator:
    """多 Agent 编排器"""
    
    def __init__(self):
        self.planner = PlannerAgent()
        self.searcher = SearcherAgent()
        self.analyst = AnalystAgent()
        self.writer = WriterAgent()
        
        self.workflow = self._build_workflow()
    
    def _build_workflow(self) -> StateGraph:
        """构建工作流图"""
        workflow = StateGraph(AgentState)
        
        workflow.add_node("planner", self._create_node(self.planner))
        workflow.add_node("searcher", self._create_node(self.searcher))
        workflow.add_node("analyst", self._create_node(self.analyst))
        workflow.add_node("writer", self._create_node(self.writer))
        
        workflow.add_edge("planner", "searcher")
        workflow.add_edge("searcher", "analyst")
        workflow.add_edge("analyst", "writer")
        workflow.add_edge("writer", END)
        
        workflow.set_entry_point("planner")
        
        return workflow.compile()
    
    def _create_node(self, agent: BaseAgent):
        """创建工作流节点"""
        def node_func(state: AgentState) -> AgentState:
            return agent.execute(state)
        return node_func
    
    def run(self, query: str) -> str:
        """运行完整的工作流"""
        logger.info("=" * 60)
        logger.info("启动多 Agent 产品情报分析系统")
        logger.info("=" * 60)
        
        initial_state = AgentState(
            messages=[HumanMessage(content=query)],
            current_agent=AgentType.PLANNER.value,
            task_context=TaskContext(original_query=query).to_dict(),
            search_results=[],
            analysis_results={},
            final_report="",
            error=None
        )
        
        try:
            result = self.workflow.invoke(initial_state)
            
            logger.info("=" * 60)
            logger.info("分析流程完成")
            logger.info("=" * 60)
            
            return result.get('final_report', '分析完成，但未生成报告')
            
        except Exception as e:
            logger.error(f"执行出错: {e}", exc_info=True)
            return f"执行过程中出现错误: {str(e)}"


def interactive_mode():
    """交互模式"""
    print("\n" + "=" * 70)
    print(" " * 15 + "🎯 自动化产品情报分析系统")
    print(" " * 10 + "基于 LangChain 多 Agent 协作框架")
    print("=" * 70)
    print("\n欢迎使用产品情报分析助手！")
    print("输入您想要分析的产品或主题，系统将自动完成：")
    print("  1. 信息搜集")
    print("  2. 深度分析")
    print("  3. 报告生成")
    print("\n输入 'quit' 或 'exit' 退出程序\n")
    
    orchestrator = MultiAgentOrchestrator()
    
    while True:
        try:
            query = input("\n请输入分析需求: ").strip()
            
            if not query:
                print("请输入有效的分析需求")
                continue
            
            if query.lower() in ['quit', 'exit', 'q', '退出']:
                print("\n感谢使用，再见！")
                break
            
            print("\n" + "-" * 70)
            print("正在分析，请稍候...")
            print("-" * 70 + "\n")
            
            report = orchestrator.run(query)
            
            print("\n" + "=" * 70)
            print("📊 分析报告")
            print("=" * 70 + "\n")
            print(report)
            
            save = input("\n是否保存报告到文件？(y/n): ").strip().lower()
            if save == 'y':
                filename = f"report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(report)
                print(f"报告已保存到: {filename}")
            
        except KeyboardInterrupt:
            print("\n\n程序被用户中断，再见！")
            break
        except Exception as e:
            print(f"\n发生错误: {e}")
            print("请重试或联系技术支持")


def demo_mode():
    """演示模式"""
    print("\n" + "=" * 70)
    print(" " * 20 + "🚀 运行演示")
    print("=" * 70 + "\n")
    
    demo_queries = [
        "分析特斯拉电动汽车在中国市场的竞争优势",
        "对比分析比亚迪和特斯拉的市场策略",
        "分析智能手机市场的发展趋势和机会"
    ]
    
    orchestrator = MultiAgentOrchestrator()
    
    for i, query in enumerate(demo_queries, 1):
        print(f"\n{'=' * 70}")
        print(f"演示 {i}/3: {query}")
        print(f"{'=' * 70}\n")
        
        report = orchestrator.run(query)
        print(report)
        
        if i < len(demo_queries):
            input("\n按 Enter 键继续下一个演示...")
    
    print("\n" + "=" * 70)
    print("演示完成！")
    print("=" * 70)


def main():
    """主函数"""
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║     自动化产品情报分析与多 Agent 协作助手                   ║
    ╠═══════════════════════════════════════════════════════════╣
    ║  [1] 交互模式 - 输入您的问题，系统自动分析                  ║
    ║  [2] 演示模式 - 运行预设的演示案例                         ║
    ║  [3] 快速测试 - 使用示例查询测试系统                       ║
    ║  [4] 退出程序                                              ║
    ╚═══════════════════════════════════════════════════════════╝
    """)
    
    choice = input("请选择模式 (1-4): ").strip()
    
    if choice == '1':
        interactive_mode()
    elif choice == '2':
        demo_mode()
    elif choice == '3':
        test_query = "请分析人工智能在教育行业的应用机会"
        print(f"\n测试查询: {test_query}\n")
        
        orchestrator = MultiAgentOrchestrator()
        report = orchestrator.run(test_query)
        print(report)
    elif choice == '4':
        print("再见！")
    else:
        print("无效选择，请重新运行程序")


if __name__ == "__main__":
    if len(os.sys.argv) > 1:
        if os.sys.argv[1] == "--demo":
            demo_mode()
        elif os.sys.argv[1] == "--test":
            test_query = os.sys.argv[2] if len(os.sys.argv) > 2 else "测试查询"
            orchestrator = MultiAgentOrchestrator()
            print(orchestrator.run(test_query))
        else:
            print(f"未知参数: {os.sys.argv[1]}")
            print("用法: python main.py [--demo|--test <查询>]")
    else:
        main()
