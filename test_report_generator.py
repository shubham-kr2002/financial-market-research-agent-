"""
Test script for the Report Generator module.
"""

import os
from financial_agent.reports import ReportGenerator, ReportSection, FinancialReport
from financial_agent.config import Config, validate_config


def test_report_generator_initialization():
    """Test report generator initialization."""
    print("\n" + "=" * 80)
    print("Testing Report Generator Initialization")
    print("=" * 80 + "\n")
    
    is_valid, missing = validate_config()
    if not is_valid:
        print("❌ Configuration invalid. Missing required keys:")
        for key in missing:
            print(f"  - {key}")
        return False
    
    print("✓ Configuration validated")
    
    try:
        generator = ReportGenerator()
        print("✓ Report Generator initialized successfully")
        print(f"  Model: {generator.model_name}")
        print(f"  Temperature: {generator.temperature}")
        return generator
    
    except Exception as e:
        print(f"❌ Failed to initialize report generator: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def test_section_generation(generator):
    """Test individual section generation."""
    print("\n" + "=" * 80)
    print("Testing Individual Section Generation")
    print("=" * 80 + "\n")
    
    sample_data = {
        "stock_data": {
            "ticker": "AAPL",
            "company_name": "Apple Inc.",
            "current_price": 195.50,
            "market_cap": 3000000000000,
            "pe_ratio": 31.5,
            "dividend_yield": 0.0045,
            "beta": 1.25,
            "day_high": 197.20,
            "day_low": 194.80,
            "volume": 45000000
        },
        "financial_metrics": {
            "company_name": "Apple Inc.",
            "profit_margins": 0.26,
            "operating_margins": 0.30,
            "return_on_equity": 1.60,
            "revenue_growth": 0.08,
            "earnings_growth": 0.11,
            "trailing_pe": 31.5,
            "price_to_book": 45.2,
            "debt_to_equity": 1.8
        }
    }
    
    try:
        print("Generating Executive Summary section...")
        section = generator.generate_section(
            section=ReportSection.EXECUTIVE_SUMMARY,
            ticker="AAPL",
            data=sample_data
        )
        
        print("\n✓ Section generated successfully")
        print(f"\nContent preview (first 300 chars):\n{section[:300]}...\n")
        return True
    
    except Exception as e:
        print(f"❌ Failed to generate section: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_full_report_generation(generator):
    """Test full report generation."""
    print("\n" + "=" * 80)
    print("Testing Full Report Generation")
    print("=" * 80 + "\n")
    
    sample_data = {
        "stock_data": {
            "ticker": "MSFT",
            "company_name": "Microsoft Corporation",
            "current_price": 380.25,
            "previous_close": 378.50,
            "market_cap": 2800000000000,
            "pe_ratio": 35.8,
            "dividend_yield": 0.0082,
            "beta": 0.95,
            "day_high": 382.00,
            "day_low": 377.80,
            "volume": 28000000,
            "fifty_two_week_high": 390.00,
            "fifty_two_week_low": 310.50,
            "sector": "Technology",
            "industry": "Software"
        },
        "financial_metrics": {
            "company_name": "Microsoft Corporation",
            "profit_margins": 0.36,
            "operating_margins": 0.42,
            "return_on_equity": 0.45,
            "revenue_growth": 0.12,
            "earnings_growth": 0.15,
            "trailing_pe": 35.8,
            "forward_pe": 32.5,
            "price_to_book": 12.8,
            "peg_ratio": 2.4,
            "debt_to_equity": 0.45,
            "current_ratio": 1.8,
            "quick_ratio": 1.7
        },
        "news": [
            {
                "title": "Microsoft announces breakthrough in AI technology",
                "source": "TechCrunch",
                "description": "Microsoft unveils next-generation AI capabilities in Azure cloud platform",
                "url": "https://example.com/news1"
            },
            {
                "title": "Cloud revenue exceeds expectations",
                "source": "Bloomberg",
                "description": "Microsoft's Azure cloud services show 30% year-over-year growth",
                "url": "https://example.com/news2"
            },
            {
                "title": "Microsoft expands gaming portfolio",
                "source": "Reuters",
                "description": "Company announces new game releases and Xbox features",
                "url": "https://example.com/news3"
            }
        ]
    }
    
    try:
        report = generator.generate_report(
            ticker="MSFT",
            data=sample_data,
            report_type="comprehensive"
        )
        
        print("\n✓ Report generated successfully")
        print(f"  Ticker: {report.ticker}")
        print(f"  Company: {report.company_name}")
        print(f"  Sections: {len(report.sections)}")
        print(f"  Generated: {report.generated_at}")
        
        return report
    
    except Exception as e:
        print(f"❌ Failed to generate report: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def test_report_formats(generator, report):
    """Test different report output formats."""
    print("\n" + "=" * 80)
    print("Testing Report Output Formats")
    print("=" * 80 + "\n")
    
    if not report:
        print("❌ No report available to test formats")
        return False
    
    try:
        # Test markdown
        print("Testing Markdown format...")
        md_content = report.to_markdown()
        print(f"✓ Markdown: {len(md_content)} characters")
        
        # Test HTML
        print("Testing HTML format...")
        html_content = report.to_html()
        print(f"✓ HTML: {len(html_content)} characters")
        
        # Test dict
        print("Testing Dictionary format...")
        dict_content = report.to_dict()
        print(f"✓ Dictionary: {len(dict_content)} keys")
        
        return True
    
    except Exception as e:
        print(f"❌ Error testing formats: {str(e)}")
        return False


def test_report_saving(generator, report):
    """Test saving reports to files."""
    print("\n" + "=" * 80)
    print("Testing Report Saving")
    print("=" * 80 + "\n")
    
    if not report:
        print("❌ No report available to save")
        return False
    
    output_dir = "test_reports"
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        # Save as markdown
        print("Saving as Markdown...")
        md_path = generator.save_report(
            report,
            f"{output_dir}/{report.ticker}_report",
            format="markdown"
        )
        
        # Save as HTML
        print("Saving as HTML...")
        html_path = generator.save_report(
            report,
            f"{output_dir}/{report.ticker}_report",
            format="html"
        )
        
        # Save as JSON
        print("Saving as JSON...")
        json_path = generator.save_report(
            report,
            f"{output_dir}/{report.ticker}_report",
            format="json"
        )
        
        print(f"\n✓ Reports saved successfully")
        print(f"  Markdown: {md_path}")
        print(f"  HTML: {html_path}")
        print(f"  JSON: {json_path}")
        
        return True
    
    except Exception as e:
        print(f"❌ Error saving reports: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def test_report_types(generator):
    """Test different report types."""
    print("\n" + "=" * 80)
    print("Testing Different Report Types")
    print("=" * 80 + "\n")
    
    sample_data = {
        "stock_data": {
            "ticker": "GOOGL",
            "company_name": "Alphabet Inc.",
            "current_price": 142.50,
            "market_cap": 1800000000000,
            "pe_ratio": 28.5
        },
        "financial_metrics": {
            "profit_margins": 0.24,
            "revenue_growth": 0.09
        }
    }
    
    report_types = ["quick", "comprehensive", "technical", "fundamental"]
    
    for report_type in report_types:
        try:
            print(f"\nGenerating {report_type} report...")
            report = generator.generate_report(
                ticker="GOOGL",
                data=sample_data,
                report_type=report_type
            )
            print(f"✓ {report_type.title()} report: {len(report.sections)} sections")
        
        except Exception as e:
            print(f"❌ Failed to generate {report_type} report: {str(e)}")
    
    return True


def display_sample_report(report):
    """Display a sample report."""
    print("\n" + "=" * 80)
    print("SAMPLE REPORT OUTPUT")
    print("=" * 80 + "\n")
    
    if not report:
        print("❌ No report to display")
        return
    
    # Display markdown version (truncated)
    md = report.to_markdown()
    
    # Show first 2000 characters
    print(md[:2000])
    print("\n... (truncated for display) ...\n")
    print(f"\nTotal report length: {len(md)} characters")
    print(f"Total sections: {len(report.sections)}")


def main():
    """Run all tests."""
    print("\n" + "=" * 80)
    print("Report Generator Test Suite")
    print("=" * 80)
    
    # Test 1: Initialization
    generator = test_report_generator_initialization()
    if not generator:
        print("\n❌ Test suite failed at initialization")
        return
    
    # Test 2: Section generation
    test_section_generation(generator)
    
    # Test 3: Full report
    report = test_full_report_generation(generator)
    
    # Test 4: Output formats
    if report:
        test_report_formats(generator, report)
    
    # Test 5: Saving reports
    if report:
        test_report_saving(generator, report)
    
    # Test 6: Different report types
    print("\nNote: Testing different report types may take time...")
    proceed = input("Continue with report type tests? (y/n): ").strip().lower()
    
    if proceed == 'y':
        test_report_types(generator)
    
    # Test 7: Display sample
    if report:
        display_sample_report(report)
    
    print("\n" + "=" * 80)
    print("Test Suite Complete")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
