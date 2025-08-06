"""Configuration management"""
from .settings import Settings, settings
from .azure_config import AzureOpenAIConfig

__all__ = ["Settings", "settings", "AzureOpenAIConfig"]