"""
Base Configuration Class
Follows Single Responsibility Principle - handles only configuration management
"""
from abc import ABC, abstractmethod
from typing import Dict, Any
import os
from pathlib import Path


class BaseConfig(ABC):
    """
    Abstract base class for configuration management.
    Follows Open/Closed Principle - open for extension, closed for modification.
    """
    
    def __init__(self, environment: str = None):
        """
        Initialize configuration for a specific environment.
        
        Args:
            environment: Environment name (dev, qa, uat, prod)
        """
        self.environment = environment or os.getenv('ENV', 'dev')
        self.base_dir = Path(__file__).parent.parent
        self.config = self._load_config()
    
    @abstractmethod
    def _load_config(self) -> Dict[str, Any]:
        """
        Abstract method to load configuration.
        Must be implemented by subclasses.
        
        Returns:
            Dictionary containing configuration settings
        """
        pass
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by key.
        
        Args:
            key: Configuration key (supports dot notation, e.g., 'app.url')
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        
        return value
    
    def get_environment(self) -> str:
        """Get current environment name."""
        return self.environment

