"""
Reports module for financial market research.
Generates professional financial research reports from structured data.
"""

from financial_agent.reports.report_generator import (
    ReportGenerator,
    ReportSection,
    ReportGeneratorError,
    FinancialReport
)

__all__ = [
    "ReportGenerator",
    "ReportSection",
    "ReportGeneratorError",
    "FinancialReport"
]
