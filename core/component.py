"""
Component Base Classes
Follows Component Pattern - reusable, composable components
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from utils.logger import Logger
from core.registry import service_registry


class IComponent(ABC):
    """
    Component interface.
    Follows Component Pattern and Interface Segregation Principle.
    """
    
    @abstractmethod
    def initialize(self, config: Dict[str, Any]) -> bool:
        """
        Initialize the component.
        
        Args:
            config: Component configuration
            
        Returns:
            True if initialization successful, False otherwise
        """
        pass
    
    @abstractmethod
    def get_name(self) -> str:
        """
        Get component name.
        
        Returns:
            Component name
        """
        pass
    
    def configure(self, config: Dict[str, Any]):
        """
        Configure the component.
        Override if needed.
        
        Args:
            config: Configuration dictionary
        """
        pass
    
    def start(self):
        """
        Start the component.
        Override if needed.
        """
        pass
    
    def stop(self):
        """
        Stop the component.
        Override if needed.
        """
        pass
    
    def cleanup(self):
        """
        Cleanup component resources.
        Override if needed.
        """
        pass


class BaseComponent(IComponent):
    """
    Base component implementation.
    Follows Component Pattern and Template Method Pattern.
    """
    
    def __init__(self, name: Optional[str] = None):
        """
        Initialize base component.
        
        Args:
            name: Optional component name
        """
        self.logger = Logger().get_logger()
        self._name = name or self.__class__.__name__
        self._config: Dict[str, Any] = {}
        self._initialized = False
        self._started = False
    
    def initialize(self, config: Dict[str, Any]) -> bool:
        """
        Initialize the component.
        
        Args:
            config: Component configuration
            
        Returns:
            True if initialization successful, False otherwise
        """
        try:
            self._config = config
            self.configure(config)
            self._initialized = True
            self.logger.info(f"Component '{self._name}' initialized")
            return True
        except Exception as e:
            self.logger.error(f"Failed to initialize component '{self._name}': {str(e)}")
            return False
    
    def get_name(self) -> str:
        """
        Get component name.
        
        Returns:
            Component name
        """
        return self._name
    
    def is_initialized(self) -> bool:
        """
        Check if component is initialized.
        
        Returns:
            True if initialized, False otherwise
        """
        return self._initialized
    
    def is_started(self) -> bool:
        """
        Check if component is started.
        
        Returns:
            True if started, False otherwise
        """
        return self._started
    
    def get_config(self) -> Dict[str, Any]:
        """
        Get component configuration.
        
        Returns:
            Configuration dictionary
        """
        return self._config.copy()


class ComponentManager:
    """
    Component manager for managing component lifecycle.
    Follows Component Pattern and Manager Pattern.
    """
    
    def __init__(self):
        """Initialize component manager."""
        self.logger = Logger().get_logger()
        self._components: Dict[str, IComponent] = {}
    
    def register(self, component: IComponent, name: Optional[str] = None):
        """
        Register a component.
        
        Args:
            component: Component instance
            name: Optional component name
        """
        component_name = name or component.get_name()
        
        if component_name in self._components:
            self.logger.warning(f"Component '{component_name}' already registered")
        
        self._components[component_name] = component
        service_registry.register(f"component.{component_name}", component)
        self.logger.info(f"Component '{component_name}' registered")
    
    def get(self, name: str) -> Optional[IComponent]:
        """
        Get a component by name.
        
        Args:
            name: Component name
            
        Returns:
            Component instance or None if not found
        """
        return self._components.get(name)
    
    def initialize_all(self, configs: Dict[str, Dict[str, Any]]):
        """
        Initialize all components.
        
        Args:
            configs: Dictionary mapping component names to their configurations
        """
        for name, component in self._components.items():
            component_config = configs.get(name, {})
            if not component.initialize(component_config):
                self.logger.error(f"Failed to initialize component '{name}'")
    
    def start_all(self):
        """Start all components."""
        for name, component in self._components.items():
            try:
                component.start()
                self.logger.info(f"Component '{name}' started")
            except Exception as e:
                self.logger.error(f"Failed to start component '{name}': {str(e)}")
    
    def stop_all(self):
        """Stop all components."""
        for name, component in self._components.items():
            try:
                component.stop()
                self.logger.info(f"Component '{name}' stopped")
            except Exception as e:
                self.logger.error(f"Failed to stop component '{name}': {str(e)}")
    
    def cleanup_all(self):
        """Cleanup all components."""
        for name, component in self._components.items():
            try:
                component.cleanup()
            except Exception as e:
                self.logger.error(f"Failed to cleanup component '{name}': {str(e)}")
    
    def list_components(self) -> List[str]:
        """
        List all registered component names.
        
        Returns:
            List of component names
        """
        return list(self._components.keys())


# Global component manager
component_manager = ComponentManager()

