"""
Data module for financial market research.
Contains data models and storage utilities.
"""

from financial_agent.data.knowledge_base import (
    FinancialKnowledgeBase,
    create_knowledge_base,
    VectorDBType,
    KnowledgeBaseError
)

from financial_agent.data.document_loader import (
    DocumentLoader,
    load_directory,
    DocumentLoaderError
)

__all__ = [
    "FinancialKnowledgeBase",
    "create_knowledge_base",
    "VectorDBType",
    "KnowledgeBaseError",
    "DocumentLoader",
    "load_directory",
    "DocumentLoaderError"
]
