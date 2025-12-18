"""
Agents module for financial market research.
Contains agent implementations for various financial research tasks.
"""

from financial_agent.agents.orchestrator import (
    FinancialResearchAgent,
    AgentOrchestratorError
)

__all__ = [
    "FinancialResearchAgent",
    "AgentOrchestratorError"
]
