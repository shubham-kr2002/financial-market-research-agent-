"""
Agent Orchestrator for Financial Market Research Agent.
Coordinates multiple tools using LangChain and Google Gemini.
"""

import os
from typing import List, Dict, Optional, Any, Tuple
from datetime import datetime
from langchain_core.tools import Tool

try:
    from langchain.agents import AgentExecutor, create_react_agent
    from langchain.memory import ConversationBufferMemory
    from langchain.prompts import PromptTemplate
    from langchain.tools import Tool
    from langchain_google_genai import ChatGoogleGenerativeAI
    from langchain.schema import HumanMessage, AIMessage, SystemMessage
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    print("Warning: langchain not fully installed. Install with: pip install langchain langchain-google-genai")

from financial_agent.config import Config
from financial_agent.tools.news_fetcher import fetch_financial_news, format_articles_for_llm
from financial_agent.tools.stock_data_fetcher import (
    fetch_stock_data,
    fetch_historical_data,
    fetch_financial_metrics,
    format_stock_data_for_llm
)
from financial_agent.data.knowledge_base import create_knowledge_base, KnowledgeBaseError

try:
    from financial_agent.reports.report_generator import ReportGenerator, FinancialReport
    REPORT_GENERATOR_AVAILABLE = True
except ImportError:
    REPORT_GENERATOR_AVAILABLE = False
    print("Warning: Report generator not available")


class AgentOrchestratorError(Exception):
    """Custom exception for agent orchestrator errors."""
    pass


class FinancialResearchAgent:
    """
    Orchestrator agent that coordinates multiple financial research tools.
    Uses LangChain and Google Gemini for intelligent task decomposition.
    """
    
    def __init__(
        self,
        model_name: str = None,
        temperature: float = None,
        max_iterations: int = None,
        enable_knowledge_base: bool = True,
        verbose: bool = False
    ):
        """
        Initialize the Financial Research Agent.
        
        Args:
            model_name: Google Gemini model name (default from config)
            temperature: Model temperature (default from config)
            max_iterations: Maximum agent iterations (default from config)
            enable_knowledge_base: Whether to enable knowledge base tool
            verbose: Enable verbose logging
        """
        if not LANGCHAIN_AVAILABLE:
            raise ImportError(
                "LangChain is required. Install with: pip install langchain langchain-google-genai"
            )
        
        if not Config.GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY is required. Set it in your .env file")
        
        # Configuration
        self.model_name = model_name or Config.GEMINI_MODEL
        self.temperature = temperature if temperature is not None else Config.GEMINI_TEMPERATURE
        self.max_iterations = max_iterations or Config.AGENT_MAX_ITERATIONS
        self.verbose = verbose or Config.AGENT_VERBOSE
        
        # Initialize LLM
        self.llm = ChatGoogleGenerativeAI(
            model=self.model_name,
            temperature=self.temperature,
            google_api_key=Config.GOOGLE_API_KEY,
            convert_system_message_to_human=True
        )
        
        # Initialize memory
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True,
            output_key="output"
        )
        
        # Initialize tools
        self.tools = self._initialize_tools(enable_knowledge_base)
        
        # Initialize agent
        self.agent_executor = self._create_agent()
        
        # Initialize report generator
        self.report_generator = None
        if REPORT_GENERATOR_AVAILABLE:
            try:
                self.report_generator = ReportGenerator(
                    model_name=self.model_name,
                    temperature=self.temperature
                )
            except Exception as e:
                print(f"  ⚠ Report generator disabled: {str(e)}")
        
        print(f"✓ Financial Research Agent initialized")
        print(f"  Model: {self.model_name}")
        print(f"  Tools: {len(self.tools)} available")
    
    def _initialize_tools(self, enable_knowledge_base: bool) -> List[Tool]:
        """
        Initialize all available tools for the agent.
        
        Args:
            enable_knowledge_base: Whether to include knowledge base tool
        
        Returns:
            List[Tool]: List of LangChain tools
        """
        tools = []
        
        # News Fetcher Tool
        def fetch_news_tool(query: str) -> str:
            """Fetch recent financial news articles about a company or topic."""
            try:
                articles = fetch_financial_news(query, max_results=5, days_back=7)
                if not articles:
                    return f"No news articles found for: {query}"
                return format_articles_for_llm(articles)
            except Exception as e:
                return f"Error fetching news: {str(e)}"
        
        tools.append(Tool(
            name="fetch_financial_news",
            func=fetch_news_tool,
            description=(
                "Fetches recent financial news articles about a company, stock ticker, or topic. "
                "Input should be a company name or stock ticker (e.g., 'Tesla', 'AAPL'). "
                "Returns recent news articles with titles, sources, and summaries."
            )
        ))
        
        # Stock Data Tool
        def fetch_stock_info_tool(ticker: str) -> str:
            """Fetch current stock information and key metrics."""
            try:
                stock_data = fetch_stock_data(ticker.strip().upper())
                return format_stock_data_for_llm(stock_data)
            except Exception as e:
                return f"Error fetching stock data for {ticker}: {str(e)}"
        
        tools.append(Tool(
            name="fetch_stock_data",
            func=fetch_stock_info_tool,
            description=(
                "Fetches current stock information including price, market cap, P/E ratio, and other metrics. "
                "Input should be a stock ticker symbol (e.g., 'AAPL', 'TSLA', 'MSFT'). "
                "Returns comprehensive stock data including current price, changes, and key metrics."
            )
        ))
        
        # Historical Data Tool
        def fetch_historical_tool(input_str: str) -> str:
            """Fetch historical stock price data."""
            try:
                # Parse input: "TICKER,PERIOD" (e.g., "AAPL,1mo")
                parts = input_str.split(',')
                ticker = parts[0].strip().upper()
                period = parts[1].strip() if len(parts) > 1 else "1mo"
                
                hist = fetch_historical_data(ticker, period=period)
                
                if hist.empty:
                    return f"No historical data available for {ticker}"
                
                # Format recent data
                recent = hist.tail(5)
                result = f"Historical data for {ticker} (last 5 periods):\n\n"
                for date, row in recent.iterrows():
                    result += f"{date.strftime('%Y-%m-%d')}: "
                    result += f"Open=${row['Open']:.2f}, Close=${row['Close']:.2f}, "
                    result += f"High=${row['High']:.2f}, Low=${row['Low']:.2f}, "
                    result += f"Volume={int(row['Volume']):,}\n"
                
                return result
            except Exception as e:
                return f"Error fetching historical data: {str(e)}"
        
        tools.append(Tool(
            name="fetch_historical_data",
            func=fetch_historical_tool,
            description=(
                "Fetches historical stock price data for technical analysis. "
                "Input format: 'TICKER,PERIOD' where PERIOD is '1d', '5d', '1mo', '3mo', '6mo', '1y', etc. "
                "Example: 'AAPL,1mo' for Apple's last month of data. "
                "Returns historical OHLCV (Open, High, Low, Close, Volume) data."
            )
        ))
        
        # Financial Metrics Tool
        def fetch_metrics_tool(ticker: str) -> str:
            """Fetch detailed financial metrics and fundamentals."""
            try:
                metrics = fetch_financial_metrics(ticker.strip().upper())
                
                # Format key metrics
                result = f"Financial Metrics for {metrics['company_name'] or ticker}:\n\n"
                
                # Profitability
                result += "Profitability:\n"
                if metrics['profit_margins']:
                    result += f"  Profit Margin: {metrics['profit_margins']*100:.2f}%\n"
                if metrics['operating_margins']:
                    result += f"  Operating Margin: {metrics['operating_margins']*100:.2f}%\n"
                if metrics['return_on_equity']:
                    result += f"  ROE: {metrics['return_on_equity']*100:.2f}%\n"
                
                # Valuation
                result += "\nValuation:\n"
                if metrics['trailing_pe']:
                    result += f"  P/E Ratio: {metrics['trailing_pe']:.2f}\n"
                if metrics['price_to_book']:
                    result += f"  P/B Ratio: {metrics['price_to_book']:.2f}\n"
                if metrics['peg_ratio']:
                    result += f"  PEG Ratio: {metrics['peg_ratio']:.2f}\n"
                
                # Growth
                result += "\nGrowth:\n"
                if metrics['revenue_growth']:
                    result += f"  Revenue Growth: {metrics['revenue_growth']*100:.2f}%\n"
                if metrics['earnings_growth']:
                    result += f"  Earnings Growth: {metrics['earnings_growth']*100:.2f}%\n"
                
                # Financial Health
                result += "\nFinancial Health:\n"
                if metrics['debt_to_equity']:
                    result += f"  Debt/Equity: {metrics['debt_to_equity']:.2f}\n"
                if metrics['current_ratio']:
                    result += f"  Current Ratio: {metrics['current_ratio']:.2f}\n"
                
                return result
            except Exception as e:
                return f"Error fetching financial metrics for {ticker}: {str(e)}"
        
        tools.append(Tool(
            name="fetch_financial_metrics",
            func=fetch_metrics_tool,
            description=(
                "Fetches detailed financial metrics and fundamentals for fundamental analysis. "
                "Input should be a stock ticker symbol (e.g., 'AAPL', 'TSLA'). "
                "Returns profitability metrics, valuation ratios, growth rates, and financial health indicators."
            )
        ))
        
        # Knowledge Base Tool (optional)
        if enable_knowledge_base:
            try:
                self.kb = create_knowledge_base(db_type="chromadb")
                
                def search_knowledge_base_tool(query: str) -> str:
                    """Search the knowledge base for relevant financial documents."""
                    try:
                        results = self.kb.search(query, k=3)
                        if not results:
                            return f"No relevant information found in knowledge base for: {query}"
                        
                        output = f"Knowledge Base Results for '{query}':\n\n"
                        for i, result in enumerate(results, 1):
                            output += f"{i}. {result['text'][:300]}...\n"
                            output += f"   Source: {result['metadata'].get('source', 'Unknown')}\n\n"
                        
                        return output
                    except Exception as e:
                        return f"Error searching knowledge base: {str(e)}"
                
                tools.append(Tool(
                    name="search_knowledge_base",
                    func=search_knowledge_base_tool,
                    description=(
                        "Searches the financial knowledge base for relevant documents and research. "
                        "Input should be a search query or question. "
                        "Returns relevant excerpts from stored financial documents, reports, and analyses."
                    )
                ))
                
                print("  ✓ Knowledge Base tool enabled")
            except Exception as e:
                print(f"  ⚠ Knowledge Base tool disabled: {str(e)}")
        
        return tools
    
    def _create_agent(self) -> AgentExecutor:
        """
        Create the LangChain agent with ReAct pattern.
        
        Returns:
            AgentExecutor: Configured agent executor
        """
        # Define the agent prompt template
        template = """You are a Financial Market Research Agent, an expert AI assistant specialized in financial analysis, market research, and investment insights.

Your role is to help users with:
- Stock analysis and research
- Financial news and market trends
- Company fundamentals and metrics
- Historical price analysis
- Investment recommendations based on data

You have access to the following tools:

{tools}

Tool Names: {tool_names}

When answering questions:
1. Break down complex queries into specific sub-tasks
2. Use appropriate tools to gather data
3. Analyze the data critically
4. Synthesize information from multiple sources
5. Provide clear, actionable insights

Always cite your sources and explain your reasoning.

Previous conversation:
{chat_history}

Question: {input}

Thought: Let me think about how to approach this question step by step.
{agent_scratchpad}"""

        prompt = PromptTemplate(
            input_variables=["input", "tools", "tool_names", "chat_history", "agent_scratchpad"],
            template=template
        )
        
        # Create the agent
        agent = create_react_agent(
            llm=self.llm,
            tools=self.tools,
            prompt=prompt
        )
        
        # Create agent executor
        agent_executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            memory=self.memory,
            verbose=self.verbose,
            max_iterations=self.max_iterations,
            handle_parsing_errors=True,
            return_intermediate_steps=True
        )
        
        return agent_executor
    
    def query(self, question: str) -> Dict[str, Any]:
        """
        Execute a query through the agent.
        
        Args:
            question: User question or research request
        
        Returns:
            Dict containing output, intermediate steps, and metadata
        """
        try:
            print(f"\n{'='*80}")
            print(f"Query: {question}")
            print(f"{'='*80}\n")
            
            # Execute the agent
            result = self.agent_executor.invoke({"input": question})
            
            response = {
                "output": result.get("output", ""),
                "intermediate_steps": result.get("intermediate_steps", []),
                "success": True,
                "timestamp": datetime.now().isoformat()
            }
            
            print(f"\n{'='*80}")
            print(f"Answer: {response['output']}")
            print(f"{'='*80}\n")
            
            return response
            
        except Exception as e:
            error_msg = f"Error executing query: {str(e)}"
            print(f"\n❌ {error_msg}\n")
            
            return {
                "output": error_msg,
                "intermediate_steps": [],
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def decompose_task(self, complex_query: str) -> List[str]:
        """
        Decompose a complex query into simpler sub-tasks.
        
        Args:
            complex_query: Complex research question
        
        Returns:
            List[str]: List of sub-tasks
        """
        try:
            prompt = f"""Break down the following complex financial research query into 3-5 specific, actionable sub-tasks.
Each sub-task should be clear and focused on gathering specific information.

Complex Query: {complex_query}

Sub-tasks (numbered list):"""

            response = self.llm.invoke([HumanMessage(content=prompt)])
            
            # Parse the response into a list
            lines = response.content.strip().split('\n')
            sub_tasks = []
            
            for line in lines:
                line = line.strip()
                # Remove numbering and clean up
                if line and (line[0].isdigit() or line.startswith('-') or line.startswith('•')):
                    # Remove leading numbers, dots, dashes, bullets
                    task = line.lstrip('0123456789.-•) ').strip()
                    if task:
                        sub_tasks.append(task)
            
            return sub_tasks if sub_tasks else [complex_query]
            
        except Exception as e:
            print(f"Error decomposing task: {str(e)}")
            return [complex_query]
    
    def research(self, topic: str, depth: str = "standard") -> Dict[str, Any]:
        """
        Conduct comprehensive research on a topic.
        
        Args:
            topic: Research topic (company, stock, market trend, etc.)
            depth: Research depth - "quick", "standard", or "deep"
        
        Returns:
            Dict containing comprehensive research results
        """
        depth_queries = {
            "quick": [
                f"What is the current stock price and key metrics for {topic}?",
                f"What are the latest news headlines about {topic}?"
            ],
            "standard": [
                f"What is the current stock price and key metrics for {topic}?",
                f"What are the latest news headlines about {topic}?",
                f"What are the financial fundamentals and metrics for {topic}?",
                f"Analyze the recent price trends for {topic}"
            ],
            "deep": [
                f"What is the current stock price and key metrics for {topic}?",
                f"What are the latest news headlines about {topic}?",
                f"What are the financial fundamentals and metrics for {topic}?",
                f"Analyze the historical price data for {topic} over the past 3 months",
                f"What is the competitive position and market sentiment for {topic}?",
                f"Provide an investment recommendation for {topic} based on all available data"
            ]
        }
        
        queries = depth_queries.get(depth, depth_queries["standard"])
        
        print(f"\n{'='*80}")
        print(f"Conducting {depth} research on: {topic}")
        print(f"{'='*80}\n")
        
        results = {
            "topic": topic,
            "depth": depth,
            "timestamp": datetime.now().isoformat(),
            "queries": [],
            "success": True
        }
        
        for i, query in enumerate(queries, 1):
            print(f"\n[{i}/{len(queries)}] {query}")
            result = self.query(query)
            results["queries"].append({
                "question": query,
                "answer": result["output"],
                "success": result["success"]
            })
            
            if not result["success"]:
                results["success"] = False
        
        # Generate summary
        summary_prompt = f"""Based on the following research results about {topic}, provide a comprehensive summary and analysis:

"""
        for i, query_result in enumerate(results["queries"], 1):
            summary_prompt += f"\n{i}. Question: {query_result['question']}\n"
            summary_prompt += f"   Answer: {query_result['answer']}\n"
        
        summary_prompt += "\n\nProvide a comprehensive summary including:\n1. Key findings\n2. Investment thesis\n3. Risks and opportunities\n4. Final recommendation"
        
        try:
            summary_response = self.llm.invoke([HumanMessage(content=summary_prompt)])
            results["summary"] = summary_response.content
        except Exception as e:
            results["summary"] = f"Error generating summary: {str(e)}"
        
        print(f"\n{'='*80}")
        print("Research Summary:")
        print(f"{'='*80}")
        print(results["summary"])
        print(f"{'='*80}\n")
        
        return results
    
    def generate_report(
        self,
        ticker: str,
        report_type: str = "comprehensive",
        save_path: Optional[str] = None
    ) -> Optional[FinancialReport]:
        """
        Generate a comprehensive financial report.
        
        Args:
            ticker: Stock ticker symbol
            report_type: Type of report (comprehensive, quick, technical, fundamental)
            save_path: Optional path to save the report
        
        Returns:
            FinancialReport object or None if report generator not available
        """
        if not self.report_generator:
            print("❌ Report generator not available")
            return None
        
        print(f"\n{'='*80}")
        print(f"Generating {report_type} report for {ticker}")
        print(f"{'='*80}\n")
        
        # Gather data using tools
        data = {}
        
        # Get stock data
        print("Fetching stock data...")
        try:
            stock_data = fetch_stock_data(ticker)
            data["stock_data"] = stock_data.to_dict()
        except Exception as e:
            print(f"  ⚠ Could not fetch stock data: {str(e)}")
        
        # Get financial metrics
        print("Fetching financial metrics...")
        try:
            metrics = fetch_financial_metrics(ticker)
            data["financial_metrics"] = metrics
        except Exception as e:
            print(f"  ⚠ Could not fetch financial metrics: {str(e)}")
        
        # Get news
        print("Fetching news...")
        try:
            news = fetch_financial_news(ticker, max_results=5)
            data["news"] = [
                {
                    "title": article.title,
                    "source": article.source,
                    "description": article.description,
                    "url": article.url
                }
                for article in news
            ]
        except Exception as e:
            print(f"  ⚠ Could not fetch news: {str(e)}")
        
        # Get historical data for technical analysis
        if report_type in ["comprehensive", "technical"]:
            print("Fetching historical data...")
            try:
                hist = fetch_historical_data(ticker, period="3mo")
                data["historical_data"] = hist
            except Exception as e:
                print(f"  ⚠ Could not fetch historical data: {str(e)}")
        
        # Generate report
        report = self.report_generator.generate_report(
            ticker=ticker,
            data=data,
            report_type=report_type
        )
        
        # Save if path provided
        if save_path:
            self.report_generator.save_report(report, save_path, format="markdown")
            self.report_generator.save_report(report, save_path, format="html")
        
        return report
    
    def clear_memory(self):
        """Clear the conversation memory."""
        self.memory.clear()
        print("✓ Conversation memory cleared")
    
    def get_conversation_history(self) -> List[Dict[str, str]]:
        """
        Get the conversation history.
        
        Returns:
            List of conversation turns
        """
        messages = self.memory.load_memory_variables({})
        return messages.get("chat_history", [])


# Example usage and interactive mode
if __name__ == "__main__":
    import sys
    
    print("=" * 80)
    print("Financial Market Research Agent - Interactive Mode")
    print("=" * 80)
    
    try:
        # Initialize agent
        agent = FinancialResearchAgent(verbose=True, enable_knowledge_base=False)
        
        # Check if query provided as command line argument
        if len(sys.argv) > 1:
            query = " ".join(sys.argv[1:])
            result = agent.query(query)
        else:
            # Interactive mode
            print("\nEnter your financial research questions.")
            print("Commands:")
            print("  'research <TICKER>' - Conduct comprehensive research")
            print("  'exit' or 'quit' - Exit the program")
            print("  'clear' - Clear conversation history")
            print("  'history' - Show conversation history")
            print()
            
            while True:
                try:
                    user_input = input("\nYou: ").strip()
                    
                    if not user_input:
                        continue
                    
                    if user_input.lower() in ['exit', 'quit']:
                        print("\nGoodbye!")
                        break
                    
                    if user_input.lower() == 'clear':
                        agent.clear_memory()
                        continue
                    
                    if user_input.lower() == 'history':
                        history = agent.get_conversation_history()
                        print("\nConversation History:")
                        for msg in history:
                            print(f"  {msg}")
                        continue
                    
                    if user_input.lower().startswith('research '):
                        topic = user_input[9:].strip()
                        agent.research(topic, depth="standard")
                    else:
                        agent.query(user_input)
                
                except KeyboardInterrupt:
                    print("\n\nGoodbye!")
                    break
                except Exception as e:
                    print(f"\n❌ Error: {str(e)}")
    
    except ValueError as e:
        print(f"\n❌ Configuration Error: {e}")
        print("Please ensure GOOGLE_API_KEY is set in your .env file")
    except ImportError as e:
        print(f"\n❌ Import Error: {e}")
        print("Install required packages: pip install langchain langchain-google-genai")
    except Exception as e:
        print(f"\n❌ Unexpected Error: {e}")
        import traceback
        traceback.print_exc()
