"""
Database Utilities
Follows Single Responsibility Principle - handles database operations only
"""
from typing import Dict, List, Any, Optional
from abc import ABC, abstractmethod
import os
from utils.logger import Logger


class BaseDBClient(ABC):
    """
    Abstract base class for database clients.
    Follows Open/Closed Principle - open for extension, closed for modification.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize database client.
        
        Args:
            config: Database configuration dictionary
        """
        self.config = config
        self.logger = Logger().get_logger()
        self.connection = None
    
    @abstractmethod
    def connect(self):
        """Establish database connection."""
        pass
    
    @abstractmethod
    def disconnect(self):
        """Close database connection."""
        pass
    
    @abstractmethod
    def execute_query(self, query: str, params: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Execute SELECT query.
        
        Args:
            query: SQL query string
            params: Query parameters
            
        Returns:
            List of result dictionaries
        """
        pass
    
    @abstractmethod
    def execute_update(self, query: str, params: Optional[Dict[str, Any]] = None) -> int:
        """
        Execute INSERT/UPDATE/DELETE query.
        
        Args:
            query: SQL query string
            params: Query parameters
            
        Returns:
            Number of affected rows
        """
        pass


class PostgreSQLClient(BaseDBClient):
    """
    PostgreSQL database client.
    Follows Single Responsibility Principle - handles PostgreSQL operations only.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize PostgreSQL client.
        
        Args:
            config: Database configuration with keys: host, port, database, user, password
        """
        super().__init__(config)
        try:
            import psycopg2
            self.psycopg2 = psycopg2
        except ImportError:
            raise ImportError("psycopg2 is required for PostgreSQL support. Install with: pip install psycopg2-binary")
    
    def connect(self):
        """Establish PostgreSQL connection."""
        try:
            self.connection = self.psycopg2.connect(
                host=self.config.get('host'),
                port=self.config.get('port', 5432),
                database=self.config.get('database'),
                user=self.config.get('user'),
                password=self.config.get('password')
            )
            self.logger.info("PostgreSQL connection established")
        except Exception as e:
            self.logger.error(f"Failed to connect to PostgreSQL: {str(e)}")
            raise
    
    def disconnect(self):
        """Close PostgreSQL connection."""
        if self.connection:
            self.connection.close()
            self.logger.info("PostgreSQL connection closed")
    
    def execute_query(self, query: str, params: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Execute SELECT query.
        
        Args:
            query: SQL query string
            params: Query parameters
            
        Returns:
            List of result dictionaries
        """
        if not self.connection:
            self.connect()
        
        try:
            cursor = self.connection.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            # Get column names
            columns = [desc[0] for desc in cursor.description]
            
            # Fetch all results
            rows = cursor.fetchall()
            
            # Convert to list of dictionaries
            results = [dict(zip(columns, row)) for row in rows]
            
            cursor.close()
            return results
        except Exception as e:
            self.logger.error(f"Query execution failed: {str(e)}")
            raise
    
    def execute_update(self, query: str, params: Optional[Dict[str, Any]] = None) -> int:
        """
        Execute INSERT/UPDATE/DELETE query.
        
        Args:
            query: SQL query string
            params: Query parameters
            
        Returns:
            Number of affected rows
        """
        if not self.connection:
            self.connect()
        
        try:
            cursor = self.connection.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            self.connection.commit()
            affected_rows = cursor.rowcount
            cursor.close()
            
            self.logger.info(f"Query affected {affected_rows} rows")
            return affected_rows
        except Exception as e:
            self.connection.rollback()
            self.logger.error(f"Update execution failed: {str(e)}")
            raise


class MySQLClient(BaseDBClient):
    """
    MySQL database client.
    Follows Single Responsibility Principle - handles MySQL operations only.
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize MySQL client.
        
        Args:
            config: Database configuration with keys: host, port, database, user, password
        """
        super().__init__(config)
        try:
            import pymysql
            self.pymysql = pymysql
        except ImportError:
            raise ImportError("pymysql is required for MySQL support. Install with: pip install pymysql")
    
    def connect(self):
        """Establish MySQL connection."""
        try:
            self.connection = self.pymysql.connect(
                host=self.config.get('host'),
                port=self.config.get('port', 3306),
                database=self.config.get('database'),
                user=self.config.get('user'),
                password=self.config.get('password'),
                cursorclass=self.pymysql.cursors.DictCursor
            )
            self.logger.info("MySQL connection established")
        except Exception as e:
            self.logger.error(f"Failed to connect to MySQL: {str(e)}")
            raise
    
    def disconnect(self):
        """Close MySQL connection."""
        if self.connection:
            self.connection.close()
            self.logger.info("MySQL connection closed")
    
    def execute_query(self, query: str, params: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Execute SELECT query.
        
        Args:
            query: SQL query string
            params: Query parameters
            
        Returns:
            List of result dictionaries
        """
        if not self.connection:
            self.connect()
        
        try:
            cursor = self.connection.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            results = cursor.fetchall()
            cursor.close()
            return results
        except Exception as e:
            self.logger.error(f"Query execution failed: {str(e)}")
            raise
    
    def execute_update(self, query: str, params: Optional[Dict[str, Any]] = None) -> int:
        """
        Execute INSERT/UPDATE/DELETE query.
        
        Args:
            query: SQL query string
            params: Query parameters
            
        Returns:
            Number of affected rows
        """
        if not self.connection:
            self.connect()
        
        try:
            cursor = self.connection.cursor()
            if params:
                cursor.execute(query, params)
            else:
                cursor.execute(query)
            
            self.connection.commit()
            affected_rows = cursor.rowcount
            cursor.close()
            
            self.logger.info(f"Query affected {affected_rows} rows")
            return affected_rows
        except Exception as e:
            self.connection.rollback()
            self.logger.error(f"Update execution failed: {str(e)}")
            raise


class DBUtils:
    """
    Database utility class for easy database operations.
    Follows Dependency Inversion Principle - depends on BaseDBClient abstraction.
    """
    
    @staticmethod
    def create_client(db_type: str, config: Dict[str, Any]) -> BaseDBClient:
        """
        Create database client based on type.
        
        Args:
            db_type: Database type ('postgresql' or 'mysql')
            config: Database configuration
            
        Returns:
            Database client instance
        """
        if db_type.lower() == 'postgresql':
            return PostgreSQLClient(config)
        elif db_type.lower() == 'mysql':
            return MySQLClient(config)
        else:
            raise ValueError(f"Unsupported database type: {db_type}")

