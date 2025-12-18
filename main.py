"""
Financial Market Research Agent - Main Entry Point
"""

import sys
from financial_agent import __version__
from financial_agent.config import Config, validate_config, print_config_status


def main():
    """
    Main entry point for the Financial Market Research Agent.
    """
    print(f"\nFinancial Market Research Agent v{__version__}")
    print("=" * 60)
    
    # Display configuration status
    is_valid, missing_keys = validate_config()
    
    if not is_valid:
        print("\n⚠️  Warning: Required API keys not configured!")
        print("Please set the following in your .env file:")
        for key in missing_keys:
            if key == "GOOGLE_API_KEY":
                print(f"  - {key} (REQUIRED)")
        print("\nRun 'python -m financial_agent.config' to see full configuration status.")
        return
    
    print("\n✓ Configuration validated successfully!")
    
    if missing_keys:
        print("\nNote: Some optional API keys are not configured:")
        for key in missing_keys:
            print(f"  - {key}")
    
    # Initialize the agent
    print("\n" + "-" * 60)
    print("Initializing Financial Research Agent...")
    print("-" * 60 + "\n")
    
    try:
        from financial_agent.agents import FinancialResearchAgent
        
        # Create agent instance
        agent = FinancialResearchAgent(
            enable_knowledge_base=False,  # Disable if quota issues
            verbose=False
        )
        
        print("\n" + "=" * 60)
        print("Financial Research Agent Ready!")
        print("=" * 60)
        print("\nAvailable commands:")
        print("  - Ask any financial research question")
        print("  - 'research <TICKER>' for comprehensive analysis")
        print("  - 'report <TICKER>' to generate full report")
        print("  - 'exit' or 'quit' to close")
        print("  - 'clear' to reset conversation")
        print("=" * 60 + "\n")
        
        # Interactive loop
        while True:
            try:
                user_input = input("You: ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() in ['exit', 'quit']:
                    print("\nThank you for using Financial Research Agent!")
                    break
                
                if user_input.lower() == 'clear':
                    agent.clear_memory()
                    continue
                
                if user_input.lower().startswith('research '):
                    topic = user_input[9:].strip()
                    agent.research(topic, depth="standard")
                elif user_input.lower().startswith('report '):
                    ticker = user_input[7:].strip()
                    report = agent.generate_report(
                        ticker=ticker,
                        report_type="comprehensive",
                        save_path=f"reports/{ticker}_report"
                    )
                    if report:
                        print("\n" + "="*60)
                        print("Report generated successfully!")
                        print(f"Saved to: reports/{ticker}_report.md and .html")
                        print("="*60 + "\n")
                else:
                    agent.query(user_input)
            
            except KeyboardInterrupt:
                print("\n\nThank you for using Financial Research Agent!")
                break
            except Exception as e:
                print(f"\n❌ Error: {str(e)}\n")
    
    except ImportError as e:
        print(f"\n❌ Import Error: {str(e)}")
        print("Please install required packages: pip install -r requirements.txt")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
