"""
Advanced PydanticAI SQL Agent - A comprehensive SQL Agent implementation 
using PydanticAI and Azure OpenAI for natural language to SQL conversion
with enterprise-grade safety mechanisms.
"""

__version__ = "0.1.0"
__author__ = "ABBAOUI Achraf"
__email__ = "achraf.abbaoui2001@gmail.com"

from .agents.sql_agent import EnhancedPydanticSQLAgent
from .database.manager import DatabaseManager
from .models.response_models import Success, InvalidRequest, DangerousQuery, QueryResponse
from .models.request_models import QueryRequest, AdvancedAnalyticsRequest
from .config.settings import settings
from .utils.logging import setup_logging

__all__ = [
    "EnhancedPydanticSQLAgent",
    "DatabaseManager",
    "Success",
    "InvalidRequest", 
    "DangerousQuery",
    "QueryResponse",
    "QueryRequest",
    "AdvancedAnalyticsRequest",
    "settings",
    "setup_logging",
]