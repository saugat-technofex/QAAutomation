"""
Environment-specific Configuration
Follows Dependency Inversion Principle - depends on BaseConfig abstraction
"""
import json
import os
from typing import Dict, Any
from pathlib import Path
from config.base_config import BaseConfig


class EnvironmentConfig(BaseConfig):
    """
    Environment-specific configuration loader.
    Follows Single Responsibility Principle - handles environment config only.
    """
    
    def __init__(self, environment: str = None):
        """
        Initialize environment configuration.
        
        Args:
            environment: Environment name (dev, qa, uat, prod)
        """
        self.environment = environment or os.getenv('ENV', 'dev')
        self.base_dir = Path(__file__).parent.parent
        self.config_file = self.base_dir / 'config' / 'environments' / f'{self.environment}.json'
        super().__init__(environment)
    
    def _load_config(self) -> Dict[str, Any]:
        """
        Load configuration from environment-specific JSON file.
        
        Returns:
            Dictionary containing environment configuration
        """
        if not self.config_file.exists():
            raise FileNotFoundError(
                f"Configuration file not found: {self.config_file}. "
                f"Please create it for environment: {self.environment}"
            )
        
        with open(self.config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        # Override with environment variables if present
        config = self._override_with_env_vars(config)
        
        return config
    
    def _override_with_env_vars(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Override configuration values with environment variables.
        Environment variables should follow pattern: ENV_KEY (uppercase)
        
        Args:
            config: Base configuration dictionary
            
        Returns:
            Updated configuration dictionary
        """
        # Override base URL if set (BASE_URL wins over app-specific defaults)
        if os.getenv('BASE_URL'):
            config['app']['base_url'] = os.getenv('BASE_URL').strip()
        elif os.getenv('MONEYFEX_UAT_BASE_URL'):
            config['app']['base_url'] = os.getenv('MONEYFEX_UAT_BASE_URL').strip()
        
        # Override browser settings
        if os.getenv('BROWSER'):
            config['browser']['name'] = os.getenv('BROWSER')
        
        if os.getenv('HEADLESS'):
            config['browser']['headless'] = os.getenv('HEADLESS').lower() == 'true'
        
        # Override timeout settings
        if os.getenv('TIMEOUT'):
            config['timeouts']['default'] = int(os.getenv('TIMEOUT'))
        
        return config

