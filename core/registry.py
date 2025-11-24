"""
Service Registry Pattern
Follows Service Locator Pattern - central registry for services
"""
from typing import Dict, Any, Optional, Type, TypeVar
from utils.logger import Logger

T = TypeVar('T')


class ServiceRegistry:
    """
    Service registry for managing and locating services.
    Follows Service Locator Pattern and Singleton Pattern.
    """
    
    _instance: Optional['ServiceRegistry'] = None
    _services: Dict[str, Any] = {}
    _service_types: Dict[str, Type] = {}
    
    def __new__(cls):
        """Singleton pattern implementation."""
        if cls._instance is None:
            cls._instance = super(ServiceRegistry, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize service registry."""
        if not hasattr(self, 'initialized'):
            self.logger = Logger().get_logger()
            self.initialized = True
    
    def register(self, name: str, service: Any, service_type: Optional[Type] = None):
        """
        Register a service instance.
        
        Args:
            name: Service name/identifier
            service: Service instance
            service_type: Optional service type/interface
        """
        self._services[name] = service
        if service_type:
            self._service_types[name] = service_type
        self.logger.debug(f"Registered service: {name}")
    
    def get(self, name: str) -> Any:
        """
        Get a service by name.
        
        Args:
            name: Service name/identifier
            
        Returns:
            Service instance
            
        Raises:
            KeyError: If service is not registered
        """
        if name not in self._services:
            raise KeyError(
                f"Service '{name}' is not registered. "
                f"Available services: {list(self._services.keys())}"
            )
        
        return self._services[name]
    
    def get_by_type(self, service_type: Type[T]) -> Optional[T]:
        """
        Get a service by type.
        
        Args:
            service_type: Service type/interface
            
        Returns:
            Service instance of specified type, or None if not found
        """
        for name, service in self._services.items():
            if isinstance(service, service_type):
                return service
        
        # Check registered types
        for name, registered_type in self._service_types.items():
            if registered_type == service_type and name in self._services:
                return self._services[name]
        
        return None
    
    def unregister(self, name: str):
        """
        Unregister a service.
        
        Args:
            name: Service name/identifier
        """
        if name in self._services:
            del self._services[name]
            if name in self._service_types:
                del self._service_types[name]
            self.logger.debug(f"Unregistered service: {name}")
    
    def is_registered(self, name: str) -> bool:
        """
        Check if a service is registered.
        
        Args:
            name: Service name/identifier
            
        Returns:
            True if registered, False otherwise
        """
        return name in self._services
    
    def list_services(self) -> Dict[str, str]:
        """
        List all registered services.
        
        Returns:
            Dictionary mapping service names to their types
        """
        return {
            name: type(service).__name__
            for name, service in self._services.items()
        }
    
    def clear(self):
        """Clear all registered services."""
        self._services.clear()
        self._service_types.clear()
        self.logger.debug("Cleared all services")


# Global service registry instance
service_registry = ServiceRegistry()

