import os
from openai import AsyncAzureOpenAI
from pydantic_ai.models.openai import OpenAIModel
import logging

logger = logging.getLogger(__name__)


class AzureOpenAIConfig:
    """Configuration for Azure OpenAI integration with PydanticAI"""
    
    def __init__(self):
        self.endpoint = os.getenv('AZURE_OPENAI_ENDPOINT')
        self.api_key = os.getenv('AZURE_OPENAI_API_KEY')
        self.deployment = os.getenv('AZURE_OPENAI_DEPLOYMENT_NAME')
        self.api_version = os.getenv('AZURE_OPENAI_API_VERSION', '2024-06-01')
        
        self._validate_config()

    def _validate_config(self):
        """Validate Azure OpenAI configuration"""
        required_vars = [
            ('AZURE_OPENAI_ENDPOINT', self.endpoint),
            ('AZURE_OPENAI_API_KEY', self.api_key),
            ('AZURE_OPENAI_DEPLOYMENT_NAME', self.deployment)
        ]
        
        missing_vars = [var_name for var_name, var_value in required_vars if not var_value]
        
        if missing_vars:
            raise ValueError(
                f"Missing required environment variables: {', '.join(missing_vars)}. "
                f"Please check your .env file or environment configuration."
            )
        
        logger.info(f"Azure OpenAI configured with endpoint: {self.endpoint}")

    def create_client(self) -> AsyncAzureOpenAI:
        """Create Azure OpenAI client for PydanticAI"""
        return AsyncAzureOpenAI(
            azure_endpoint=self.endpoint,
            api_version=self.api_version,
            api_key=self.api_key,
        )

    def create_model(self) -> OpenAIModel:
        """Create OpenAI model for PydanticAI with Azure provider"""
        try:
            azure_client = self.create_client()
            
            model = OpenAIModel(
                self.deployment,
                openai_client=azure_client,
            )
            
            logger.info(f"Azure OpenAI model created: {self.deployment}")
            return model
            
        except Exception as e:
            logger.error(f"Failed to create Azure OpenAI model: {e}")
            raise

    @property
    def model_info(self) -> dict:
        """Get model configuration info"""
        return {
            "endpoint": self.endpoint,
            "deployment": self.deployment,
            "api_version": self.api_version,
            "provider": "Azure OpenAI"
        }