"""
Adapter Pattern Implementation
Follows Adapter Pattern - adapts incompatible interfaces
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, Type, TypeVar
from utils.logger import Logger

T = TypeVar('T')


class IAdapter(ABC):
    """
    Adapter interface.
    Follows Adapter Pattern and Interface Segregation Principle.
    """
    
    @abstractmethod
    def adapt(self, source: Any, target_type: Type[T]) -> T:
        """
        Adapt source object to target type.
        
        Args:
            source: Source object to adapt
            target_type: Target type/interface
            
        Returns:
            Adapted object
        """
        pass
    
    @abstractmethod
    def can_adapt(self, source: Any, target_type: Type) -> bool:
        """
        Check if adapter can adapt source to target type.
        
        Args:
            source: Source object
            target_type: Target type
            
        Returns:
            True if can adapt, False otherwise
        """
        pass


class AdapterRegistry:
    """
    Adapter registry for managing adapters.
    Follows Adapter Pattern with Registry Pattern.
    """
    
    def __init__(self):
        """Initialize adapter registry."""
        self.logger = Logger().get_logger()
        self._adapters: Dict[tuple, IAdapter] = {}  # (source_type, target_type) -> adapter
    
    def register(
        self,
        source_type: Type,
        target_type: Type,
        adapter: IAdapter
    ):
        """
        Register an adapter.
        
        Args:
            source_type: Source type
            target_type: Target type
            adapter: Adapter instance
        """
        key = (source_type, target_type)
        self._adapters[key] = adapter
        self.logger.debug(f"Registered adapter: {source_type.__name__} -> {target_type.__name__}")
    
    def adapt(self, source: Any, target_type: Type[T]) -> Optional[T]:
        """
        Adapt source object to target type.
        
        Args:
            source: Source object
            target_type: Target type
            
        Returns:
            Adapted object or None if no adapter found
        """
        source_type = type(source)
        key = (source_type, target_type)
        
        # Try exact match
        if key in self._adapters:
            adapter = self._adapters[key]
            if adapter.can_adapt(source, target_type):
                return adapter.adapt(source, target_type)
        
        # Try to find compatible adapter
        for (src, tgt), adapter in self._adapters.items():
            if (issubclass(source_type, src) or src == source_type) and tgt == target_type:
                if adapter.can_adapt(source, target_type):
                    return adapter.adapt(source, target_type)
        
        self.logger.warning(
            f"No adapter found for {source_type.__name__} -> {target_type.__name__}"
        )
        return None
    
    def has_adapter(self, source_type: Type, target_type: Type) -> bool:
        """
        Check if adapter exists for source and target types.
        
        Args:
            source_type: Source type
            target_type: Target type
            
        Returns:
            True if adapter exists, False otherwise
        """
        key = (source_type, target_type)
        return key in self._adapters


# Global adapter registry
adapter_registry = AdapterRegistry()

