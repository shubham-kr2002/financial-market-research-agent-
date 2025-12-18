# Report Generator Documentation

## Overview

The Report Generator module synthesizes data from multiple sources (news, financial data, sentiment analysis, competitor data) into professional, coherent financial research reports using Google Gemini LLM.

## Features

### 1. **Multi-Source Data Integration**
- Accepts structured data from various sources
- Handles stock data, financial metrics, news, historical data
- Flexible data format support

### 2. **LLM-Powered Synthesis**
- Uses Google Gemini to generate coherent narratives
- Context-aware content generation
- Professional financial analysis tone

### 3. **Comprehensive Report Sections**
- **Executive Summary**: High-level overview
- **Company Overview**: Business description and market position
- **Financial Analysis**: Profitability, valuation, growth metrics
- **Sentiment Analysis**: Market sentiment and news analysis
- **Technical Analysis**: Price trends and patterns
- **News Summary**: Recent developments and events
- **Competitor Analysis**: Competitive positioning
- **Risk Assessment**: Risk factors and considerations
- **Investment Outlook**: Short, medium, and long-term outlook
- **Recommendations**: Investment rating and actionable advice

### 4. **Multiple Output Formats**
- **Markdown**: Clean, readable format
- **HTML**: Professional web-ready format with styling
- **JSON**: Structured data format

### 5. **Flexible Report Types**
- **Comprehensive**: All available sections
- **Quick**: Executive summary, overview, recommendations
- **Technical**: Focus on technical analysis
- **Fundamental**: Focus on fundamentals and financials

## Installation

The report generator is included in the Financial Market Research Agent package:

```bash
pip install langchain langchain-google-genai
```

## Usage

### Basic Usage

```python
from financial_agent.reports import ReportGenerator

# Initialize generator
generator = ReportGenerator()

# Prepare data
data = {
    "stock_data": {
        "ticker": "AAPL",
        "company_name": "Apple Inc.",
        "current_price": 195.50,
        "market_cap": 3000000000000,
        "pe_ratio": 31.5
    },
    "financial_metrics": {
        "profit_margins": 0.26,
        "return_on_equity": 1.60
    },
    "news": [
        {
            "title": "Apple announces new features",
            "source": "TechCrunch",
            "description": "Latest product updates"
        }
    ]
}

# Generate report
report = generator.generate_report(
    ticker="AAPL",
    data=data,
    report_type="comprehensive"
)

# Display or save
print(report.to_markdown())
generator.save_report(report, "reports/AAPL_report", format="html")
```

### Using with Agent Orchestrator

```python
from financial_agent.agents import FinancialResearchAgent

# Initialize agent (includes report generator)
agent = FinancialResearchAgent()

# Generate report with automatic data gathering
report = agent.generate_report(
    ticker="MSFT",
    report_type="comprehensive",
    save_path="reports/MSFT_analysis"
)
```

### Interactive Mode

```bash
# Run main.py
python main.py

# Use report command
You: report AAPL

# Report is generated and saved automatically
```

## Report Structure

### Data Input Format

```python
data = {
    "stock_data": {
        "ticker": str,
        "company_name": str,
        "current_price": float,
        "market_cap": float,
        "pe_ratio": float,
        "dividend_yield": float,
        "beta": float,
        # ... additional metrics
    },
    "financial_metrics": {
        "profit_margins": float,
        "operating_margins": float,
        "return_on_equity": float,
        "revenue_growth": float,
        "earnings_growth": float,
        # ... additional metrics
    },
    "news": [
        {
            "title": str,
            "source": str,
            "description": str,
            "url": str
        }
    ],
    "historical_data": pandas.DataFrame,  # OHLCV data
    "competitors": dict,  # Optional
    "sentiment": dict  # Optional
}
```

### Report Sections

Each section is generated based on available data:

1. **Executive Summary** (Always included)
   - 3-4 paragraph overview
   - Key highlights
   - Investment thesis summary

2. **Company Overview** (If stock/metrics data available)
   - Business description
   - Industry and market position
   - Key products/services
   - Market capitalization

3. **Financial Analysis** (If metrics available)
   - Profitability analysis
   - Valuation metrics
   - Growth rates
   - Financial health indicators

4. **Sentiment Analysis** (If news available)
   - Market sentiment assessment
   - Key themes in coverage
   - Investor concerns/excitement

5. **Technical Analysis** (If historical data available)
   - Price trends
   - Support/resistance levels
   - Volume analysis
   - Technical indicators

6. **News Summary** (If news available)
   - Recent developments
   - News categorization
   - Impact assessment

7. **Competitor Analysis** (If competitor data available)
   - Competitive positioning
   - Relative strengths
   - Market share

8. **Risk Assessment** (Always included)
   - Company-specific risks
   - Industry risks
   - Market risks
   - Overall risk rating

9. **Investment Outlook** (Always included)
   - Short-term outlook
   - Medium-term outlook
   - Long-term outlook
   - Key catalysts

10. **Recommendations** (Always included)
    - Investment rating
    - Target price (if applicable)
    - Investment thesis
    - Who should invest
    - Disclaimers

## API Reference

### ReportGenerator Class

#### Constructor

```python
ReportGenerator(
    model_name: str = None,      # Gemini model (default from config)
    temperature: float = None,    # Generation temperature (default 0.7)
    max_tokens: int = None       # Max tokens (default from config)
)
```

#### Methods

**`generate_report()`**
```python
generate_report(
    ticker: str,                          # Stock ticker
    data: Dict[str, Any],                # Data dictionary
    report_type: str = "comprehensive",  # Report type
    sections: Optional[List[ReportSection]] = None  # Specific sections
) -> FinancialReport
```

Generates a complete financial research report.

**`generate_section()`**
```python
generate_section(
    section: ReportSection,    # Section to generate
    ticker: str,               # Stock ticker
    data: Dict[str, Any]      # Data dictionary
) -> str
```

Generates a single report section.

**`save_report()`**
```python
save_report(
    report: FinancialReport,  # Report object
    filepath: str,            # Save path
    format: str = "markdown"  # Output format
) -> str
```

Saves report to file. Returns filepath.

### FinancialReport Class

#### Attributes

- `ticker`: Stock ticker symbol
- `company_name`: Company name
- `generated_at`: Timestamp
- `report_type`: Type of report
- `sections`: Dictionary of section content
- `metadata`: Additional metadata

#### Methods

**`to_markdown()`**
```python
to_markdown() -> str
```

Converts report to Markdown format.

**`to_html()`**
```python
to_html() -> str
```

Converts report to styled HTML format.

**`to_dict()`**
```python
to_dict() -> Dict[str, Any]
```

Converts report to dictionary format.

### ReportSection Enum

Available section types:
- `EXECUTIVE_SUMMARY`
- `COMPANY_OVERVIEW`
- `FINANCIAL_ANALYSIS`
- `SENTIMENT_ANALYSIS`
- `TECHNICAL_ANALYSIS`
- `NEWS_SUMMARY`
- `COMPETITOR_ANALYSIS`
- `RISK_ASSESSMENT`
- `INVESTMENT_OUTLOOK`
- `RECOMMENDATIONS`

## Report Types

### Comprehensive Report
```python
report_type="comprehensive"
```
- All available sections
- Detailed analysis
- ~5000-10000 words
- Best for: In-depth research

### Quick Report
```python
report_type="quick"
```
- Executive summary, overview, recommendations
- Concise analysis
- ~1000-2000 words
- Best for: Quick insights

### Technical Report
```python
report_type="technical"
```
- Focus on technical analysis
- Price trends and patterns
- ~2000-3000 words
- Best for: Trading decisions

### Fundamental Report
```python
report_type="fundamental"
```
- Focus on fundamentals
- Financial metrics and valuation
- ~3000-5000 words
- Best for: Value investing

## Output Formats

### Markdown

Professional, readable format:
```markdown
# Financial Research Report: Apple Inc. (AAPL)

**Generated:** 2025-12-18 10:30:00
**Report Type:** comprehensive

---

## Executive Summary

[Content...]

## Company Overview

[Content...]
```

### HTML

Styled web-ready format with:
- Professional typography
- Responsive design
- Clean layout
- Print-friendly

### JSON

Structured data format:
```json
{
  "ticker": "AAPL",
  "company_name": "Apple Inc.",
  "generated_at": "2025-12-18 10:30:00",
  "report_type": "comprehensive",
  "sections": {
    "executive_summary": "...",
    "company_overview": "..."
  },
  "metadata": {}
}
```

## Examples

### Example 1: Basic Report

```python
from financial_agent.reports import ReportGenerator

generator = ReportGenerator()

data = {
    "stock_data": {
        "ticker": "TSLA",
        "company_name": "Tesla Inc.",
        "current_price": 245.50
    }
}

report = generator.generate_report("TSLA", data)
print(report.to_markdown())
```

### Example 2: With Agent Integration

```python
from financial_agent.agents import FinancialResearchAgent

agent = FinancialResearchAgent()

# Agent automatically gathers all available data
report = agent.generate_report(
    ticker="NVDA",
    report_type="comprehensive",
    save_path="reports/NVDA_deep_dive"
)
```

### Example 3: Custom Sections

```python
from financial_agent.reports import ReportGenerator, ReportSection

generator = ReportGenerator()

# Generate only specific sections
sections = [
    ReportSection.EXECUTIVE_SUMMARY,
    ReportSection.FINANCIAL_ANALYSIS,
    ReportSection.RECOMMENDATIONS
]

report = generator.generate_report(
    ticker="GOOGL",
    data=data,
    sections=sections
)
```

### Example 4: Batch Report Generation

```python
tickers = ["AAPL", "MSFT", "GOOGL", "AMZN"]

for ticker in tickers:
    report = agent.generate_report(
        ticker=ticker,
        report_type="quick",
        save_path=f"reports/{ticker}_quick"
    )
    print(f"✓ Generated report for {ticker}")
```

## Configuration

### Environment Variables

```bash
# .env file
GOOGLE_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-1.5-pro
GEMINI_TEMPERATURE=0.7
GEMINI_MAX_TOKENS=2000
```

### Programmatic Configuration

```python
generator = ReportGenerator(
    model_name="gemini-1.5-pro",
    temperature=0.5,  # More focused output
    max_tokens=3000   # Longer sections
)
```

## Best Practices

### 1. Data Quality
- Provide as much data as possible
- Ensure data is current and accurate
- Include news for better context

### 2. Report Type Selection
- Use "quick" for screening
- Use "comprehensive" for deep analysis
- Use "technical" for trading
- Use "fundamental" for investing

### 3. Section Customization
- Include only relevant sections
- Skip sections with insufficient data
- Focus on your analysis needs

### 4. Output Format
- Markdown for documentation
- HTML for presentations
- JSON for data pipelines

### 5. Error Handling
```python
try:
    report = generator.generate_report(ticker, data)
except ReportGeneratorError as e:
    print(f"Report generation failed: {e}")
```

## Performance Considerations

### Token Usage
- Executive Summary: ~500-800 tokens
- Company Overview: ~600-900 tokens
- Financial Analysis: ~800-1200 tokens
- Full Report: ~4000-8000 tokens

### Generation Time
- Single Section: 3-8 seconds
- Quick Report: 10-20 seconds
- Comprehensive Report: 30-90 seconds

### Cost Estimates (Google Gemini)
- Quick Report: ~$0.01-0.02
- Comprehensive Report: ~$0.05-0.10
- Batch (10 reports): ~$0.50-1.00

## Troubleshooting

### Issue: Section Generation Fails

**Problem**: "Failed to generate section X"

**Solutions**:
1. Check data completeness
2. Verify API key is valid
3. Check API quota limits
4. Try lower temperature setting

### Issue: Report Too Short

**Problem**: Sections are very brief

**Solutions**:
1. Provide more detailed input data
2. Increase max_tokens parameter
3. Use "comprehensive" report type
4. Check temperature setting (try 0.7-0.9)

### Issue: Formatting Issues

**Problem**: Output format is incorrect

**Solutions**:
1. Use appropriate format method (to_markdown, to_html)
2. Check file extension matches format
3. Verify file permissions for saving

### Issue: API Quota Exceeded

**Problem**: "429 quota exceeded"

**Solutions**:
1. Wait for quota reset (typically 60 seconds)
2. Upgrade to paid API tier
3. Reduce report frequency
4. Use caching for repeated requests

## Integration Examples

### With Flask Web App

```python
from flask import Flask, jsonify, request
from financial_agent.agents import FinancialResearchAgent

app = Flask(__name__)
agent = FinancialResearchAgent()

@app.route('/generate-report', methods=['POST'])
def generate_report():
    ticker = request.json.get('ticker')
    report_type = request.json.get('type', 'comprehensive')
    
    report = agent.generate_report(ticker, report_type)
    
    return jsonify({
        'ticker': report.ticker,
        'html': report.to_html(),
        'generated_at': report.generated_at
    })
```

### With Streamlit Dashboard

```python
import streamlit as st
from financial_agent.agents import FinancialResearchAgent

st.title("Financial Report Generator")

ticker = st.text_input("Enter Stock Ticker")
report_type = st.selectbox("Report Type", 
    ["comprehensive", "quick", "technical", "fundamental"])

if st.button("Generate Report"):
    agent = FinancialResearchAgent()
    report = agent.generate_report(ticker, report_type)
    
    st.markdown(report.to_markdown())
    st.download_button("Download HTML", 
        report.to_html(), 
        f"{ticker}_report.html")
```

### With Scheduled Jobs

```python
import schedule
import time
from financial_agent.agents import FinancialResearchAgent

def generate_daily_reports():
    agent = FinancialResearchAgent()
    tickers = ["AAPL", "MSFT", "GOOGL"]
    
    for ticker in tickers:
        report = agent.generate_report(
            ticker=ticker,
            report_type="quick",
            save_path=f"daily_reports/{ticker}"
        )
        print(f"Generated report for {ticker}")

schedule.every().day.at("09:00").do(generate_daily_reports)

while True:
    schedule.run_pending()
    time.sleep(60)
```

## Advanced Features

### Custom Prompts

Extend the generator with custom section prompts:

```python
class CustomReportGenerator(ReportGenerator):
    def _get_section_prompt(self, section, ticker, company_name, data):
        if section == ReportSection.CUSTOM:
            return f"Custom analysis for {company_name}..."
        return super()._get_section_prompt(section, ticker, company_name, data)
```

### Multi-Language Support

Generate reports in different languages:

```python
def generate_multilingual_report(ticker, language="en"):
    prompt_suffix = {
        "en": "in English",
        "es": "en Español",
        "fr": "en Français"
    }
    
    # Modify prompts with language suffix
    # ... implementation
```

## Support

For issues or questions:
1. Check data format matches expected structure
2. Verify API configuration
3. Run test suite: `python test_report_generator.py`
4. Check logs for detailed errors

## Future Enhancements

- [ ] PDF export format
- [ ] Charts and visualizations
- [ ] Multi-company comparison reports
- [ ] Custom report templates
- [ ] Automated email delivery
- [ ] Real-time report updates

## License

Part of the Financial Market Research Agent project.
