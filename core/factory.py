"""
Factory Pattern Implementation
Follows Factory Pattern - creates objects without specifying exact classes
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Type, Optional, TypeVar
from utils.logger import Logger

T = TypeVar('T')


class BaseFactory(ABC):
    """
    Abstract factory base class.
    Follows Factory Pattern and Open/Closed Principle.
    """
    
    def __init__(self):
        """Initialize factory."""
        self.logger = Logger().get_logger()
        self._registry: Dict[str, Type] = {}
    
    def register(self, name: str, component_class: Type[T]):
        """
        Register a component class.
        
        Args:
            name: Component name/identifier
            component_class: Component class to register
        """
        self._registry[name] = component_class
        self.logger.debug(f"Registered component: {name}")
    
    def unregister(self, name: str):
        """
        Unregister a component.
        
        Args:
            name: Component name/identifier
        """
        if name in self._registry:
            del self._registry[name]
            self.logger.debug(f"Unregistered component: {name}")
    
    @abstractmethod
    def create(self, name: str, *args, **kwargs) -> Any:
        """
        Create a component instance.
        
        Args:
            name: Component name/identifier
            *args: Positional arguments for component
            **kwargs: Keyword arguments for component
            
        Returns:
            Component instance
        """
        pass
    
    def get_registered(self) -> Dict[str, Type]:
        """
        Get all registered components.
        
        Returns:
            Dictionary of registered components
        """
        return self._registry.copy()


class ComponentFactory(BaseFactory):
    """
    Generic component factory.
    Follows Factory Pattern - creates components dynamically.
    """
    
    def create(self, name: str, *args, **kwargs) -> Any:
        """
        Create a component instance.
        
        Args:
            name: Component name/identifier
            *args: Positional arguments for component
            **kwargs: Keyword arguments for component
            
        Returns:
            Component instance
            
        Raises:
            ValueError: If component is not registered
        """
        if name not in self._registry:
            raise ValueError(
                f"Component '{name}' is not registered. "
                f"Available components: {list(self._registry.keys())}"
            )
        
        component_class = self._registry[name]
        self.logger.debug(f"Creating component: {name}")
        
        try:
            return component_class(*args, **kwargs)
        except Exception as e:
            self.logger.error(f"Failed to create component '{name}': {str(e)}")
            raise


class SingletonFactory(BaseFactory):
    """
    Singleton factory - ensures only one instance per component.
    Follows Singleton Pattern combined with Factory Pattern.
    """
    
    def __init__(self):
        """Initialize singleton factory."""
        super().__init__()
        self._instances: Dict[str, Any] = {}
    
    def create(self, name: str, *args, **kwargs) -> Any:
        """
        Create or return existing singleton instance.
        
        Args:
            name: Component name/identifier
            *args: Positional arguments for component
            **kwargs: Keyword arguments for component
            
        Returns:
            Singleton component instance
        """
        if name not in self._instances:
            if name not in self._registry:
                raise ValueError(
                    f"Component '{name}' is not registered. "
                    f"Available components: {list(self._registry.keys())}"
                )
            
            component_class = self._registry[name]
            self.logger.debug(f"Creating singleton instance: {name}")
            self._instances[name] = component_class(*args, **kwargs)
        
        return self._instances[name]
    
    def reset(self, name: Optional[str] = None):
        """
        Reset singleton instance(s).
        
        Args:
            name: Optional component name (if None, resets all)
        """
        if name:
            if name in self._instances:
                del self._instances[name]
                self.logger.debug(f"Reset singleton instance: {name}")
        else:
            self._instances.clear()
            self.logger.debug("Reset all singleton instances")

