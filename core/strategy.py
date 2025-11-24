"""
Strategy Pattern Implementation
Follows Strategy Pattern - interchangeable algorithms/behaviors
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Type, TypeVar, Optional
from utils.logger import Logger

T = TypeVar('T')


class IStrategy(ABC):
    """
    Strategy interface.
    Follows Strategy Pattern and Interface Segregation Principle.
    """
    
    @abstractmethod
    def execute(self, *args, **kwargs) -> Any:
        """
        Execute the strategy.
        
        Args:
            *args: Positional arguments
            **kwargs: Keyword arguments
            
        Returns:
            Strategy execution result
        """
        pass


class StrategyContext:
    """
    Strategy context - uses different strategies interchangeably.
    Follows Strategy Pattern.
    """
    
    def __init__(self, strategy: Optional[IStrategy] = None):
        """
        Initialize strategy context.
        
        Args:
            strategy: Optional initial strategy
        """
        self.logger = Logger().get_logger()
        self._strategy = strategy
    
    def set_strategy(self, strategy: IStrategy):
        """
        Set the strategy to use.
        
        Args:
            strategy: Strategy instance
        """
        self._strategy = strategy
        self.logger.debug(f"Strategy set: {type(strategy).__name__}")
    
    def execute(self, *args, **kwargs) -> Any:
        """
        Execute the current strategy.
        
        Args:
            *args: Positional arguments for strategy
            **kwargs: Keyword arguments for strategy
            
        Returns:
            Strategy execution result
            
        Raises:
            ValueError: If no strategy is set
        """
        if self._strategy is None:
            raise ValueError("No strategy set. Use set_strategy() first.")
        
        return self._strategy.execute(*args, **kwargs)


class StrategyRegistry:
    """
    Strategy registry for managing multiple strategies.
    Follows Strategy Pattern with Registry Pattern.
    """
    
    def __init__(self):
        """Initialize strategy registry."""
        self.logger = Logger().get_logger()
        self._strategies: Dict[str, IStrategy] = {}
        self._default_strategy: Optional[str] = None
    
    def register(self, name: str, strategy: IStrategy, is_default: bool = False):
        """
        Register a strategy.
        
        Args:
            name: Strategy name/identifier
            strategy: Strategy instance
            is_default: Whether this is the default strategy
        """
        self._strategies[name] = strategy
        if is_default or self._default_strategy is None:
            self._default_strategy = name
        self.logger.debug(f"Registered strategy: {name}")
    
    def get(self, name: Optional[str] = None) -> IStrategy:
        """
        Get a strategy by name.
        
        Args:
            name: Strategy name (uses default if not provided)
            
        Returns:
            Strategy instance
            
        Raises:
            KeyError: If strategy is not found
        """
        strategy_name = name or self._default_strategy
        
        if strategy_name is None:
            raise ValueError("No default strategy set and no strategy name provided")
        
        if strategy_name not in self._strategies:
            raise KeyError(
                f"Strategy '{strategy_name}' is not registered. "
                f"Available strategies: {list(self._strategies.keys())}"
            )
        
        return self._strategies[strategy_name]
    
    def set_default(self, name: str):
        """
        Set default strategy.
        
        Args:
            name: Strategy name
        """
        if name not in self._strategies:
            raise KeyError(f"Strategy '{name}' is not registered")
        
        self._default_strategy = name
        self.logger.debug(f"Default strategy set: {name}")
    
    def list_strategies(self) -> List[str]:
        """
        List all registered strategy names.
        
        Returns:
            List of strategy names
        """
        return list(self._strategies.keys())


# Import List for type hints
from typing import List

