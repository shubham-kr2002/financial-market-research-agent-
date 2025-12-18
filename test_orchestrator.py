"""
Test script for the Financial Research Agent Orchestrator.
"""

from financial_agent.agents import FinancialResearchAgent
from financial_agent.config import Config, validate_config


def test_agent_initialization():
    """Test agent initialization."""
    print("\n" + "=" * 80)
    print("Testing Financial Research Agent Initialization")
    print("=" * 80 + "\n")
    
    # Validate configuration
    is_valid, missing = validate_config()
    if not is_valid:
        print("❌ Configuration invalid. Missing required keys:")
        for key in missing:
            print(f"  - {key}")
        return False
    
    print("✓ Configuration validated")
    
    try:
        # Initialize agent (without knowledge base to avoid quota issues)
        agent = FinancialResearchAgent(
            enable_knowledge_base=False,
            verbose=True
        )
        
        print("✓ Agent initialized successfully")
        print(f"  Tools available: {len(agent.tools)}")
        print(f"  Max iterations: {agent.max_iterations}")
        print(f"  Model: {agent.model_name}")
        
        return agent
    
    except Exception as e:
        print(f"❌ Failed to initialize agent: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def test_simple_query(agent):
    """Test a simple query."""
    print("\n" + "=" * 80)
    print("Testing Simple Query")
    print("=" * 80 + "\n")
    
    query = "What is the current stock price of Apple (AAPL)?"
    
    try:
        result = agent.query(query)
        
        if result["success"]:
            print("✓ Query executed successfully")
            print(f"\nAnswer Preview: {result['output'][:200]}...")
            return True
        else:
            print(f"❌ Query failed: {result.get('error', 'Unknown error')}")
            return False
    
    except Exception as e:
        print(f"❌ Error during query: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_task_decomposition(agent):
    """Test task decomposition."""
    print("\n" + "=" * 80)
    print("Testing Task Decomposition")
    print("=" * 80 + "\n")
    
    complex_query = "Should I invest in Tesla stock based on recent performance and news?"
    
    try:
        sub_tasks = agent.decompose_task(complex_query)
        
        print(f"Complex Query: {complex_query}\n")
        print(f"Sub-tasks ({len(sub_tasks)}):")
        for i, task in enumerate(sub_tasks, 1):
            print(f"  {i}. {task}")
        
        print("\n✓ Task decomposition successful")
        return True
    
    except Exception as e:
        print(f"❌ Error during task decomposition: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_multi_tool_query(agent):
    """Test a query that requires multiple tools."""
    print("\n" + "=" * 80)
    print("Testing Multi-Tool Query")
    print("=" * 80 + "\n")
    
    query = "Give me the current price and latest news for Microsoft (MSFT)"
    
    try:
        result = agent.query(query)
        
        if result["success"]:
            print("✓ Multi-tool query executed successfully")
            print(f"\nIntermediate steps: {len(result.get('intermediate_steps', []))}")
            return True
        else:
            print(f"❌ Query failed: {result.get('error', 'Unknown error')}")
            return False
    
    except Exception as e:
        print(f"❌ Error during multi-tool query: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests."""
    print("\n" + "=" * 80)
    print("Financial Research Agent Orchestrator - Test Suite")
    print("=" * 80)
    
    # Test 1: Initialization
    agent = test_agent_initialization()
    if not agent:
        print("\n❌ Test suite failed at initialization")
        return
    
    # Test 2: Task Decomposition
    test_task_decomposition(agent)
    
    # Test 3: Simple Query
    print("\nNote: The following tests will make API calls and may take time...")
    proceed = input("Continue with live API tests? (y/n): ").strip().lower()
    
    if proceed == 'y':
        test_simple_query(agent)
        
        # Test 4: Multi-tool Query
        test_multi_tool_query(agent)
    
    print("\n" + "=" * 80)
    print("Test Suite Complete")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
