from sqlalchemy import create_engine, Engine
from sqlalchemy.pool import QueuePool
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class DatabaseConnection:
    """Database connection management with connection pooling"""
    
    def __init__(self, connection_string: str, **kwargs):
        self.connection_string = connection_string
        self._engine: Optional[Engine] = None
        self.pool_size = kwargs.get('pool_size', 5)
        self.max_overflow = kwargs.get('max_overflow', 10)
        self.pool_timeout = kwargs.get('pool_timeout', 30)
        self.pool_recycle = kwargs.get('pool_recycle', 3600)

    def get_engine(self) -> Engine:
        """Get or create SQLAlchemy engine with connection pooling"""
        if self._engine is None:
            self._engine = create_engine(
                self.connection_string,
                poolclass=QueuePool,
                pool_size=self.pool_size,
                max_overflow=self.max_overflow,
                pool_timeout=self.pool_timeout,
                pool_recycle=self.pool_recycle,
                echo=False,  # Set to True for SQL debugging
            )
            logger.info("Database engine created with connection pooling")
        return self._engine

    def close(self):
        """Close all database connections"""
        if self._engine:
            self._engine.dispose()
            self._engine = None
            logger.info("Database connections closed")