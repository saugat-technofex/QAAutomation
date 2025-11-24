"""
Plugin System
Follows Plugin Pattern - extensible architecture for plugins
"""
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Type
from pathlib import Path
import importlib
import importlib.util
import inspect
from utils.logger import Logger
from core.registry import service_registry


class IPlugin(ABC):
    """
    Plugin interface.
    Follows Interface Segregation Principle.
    """
    
    @abstractmethod
    def initialize(self, context: Dict[str, Any]) -> bool:
        """
        Initialize the plugin.
        
        Args:
            context: Plugin context dictionary
            
        Returns:
            True if initialization successful, False otherwise
        """
        pass
    
    @abstractmethod
    def get_name(self) -> str:
        """
        Get plugin name.
        
        Returns:
            Plugin name
        """
        pass
    
    @abstractmethod
    def get_version(self) -> str:
        """
        Get plugin version.
        
        Returns:
            Plugin version
        """
        pass
    
    def cleanup(self):
        """
        Cleanup plugin resources.
        Override if needed.
        """
        pass


class PluginManager:
    """
    Plugin manager for loading and managing plugins.
    Follows Plugin Pattern and Single Responsibility Principle.
    """
    
    def __init__(self):
        """Initialize plugin manager."""
        self.logger = Logger().get_logger()
        self._plugins: Dict[str, IPlugin] = {}
        self._plugin_paths: Dict[str, Path] = {}
        self._context: Dict[str, Any] = {}
    
    def set_context(self, context: Dict[str, Any]):
        """
        Set plugin context.
        
        Args:
            context: Context dictionary for plugins
        """
        self._context = context
    
    def register_plugin(self, plugin: IPlugin, name: Optional[str] = None):
        """
        Register a plugin instance.
        
        Args:
            plugin: Plugin instance
            name: Optional plugin name (uses plugin.get_name() if not provided)
        """
        plugin_name = name or plugin.get_name()
        
        if plugin_name in self._plugins:
            self.logger.warning(f"Plugin '{plugin_name}' already registered, replacing...")
        
        # Initialize plugin
        if plugin.initialize(self._context):
            self._plugins[plugin_name] = plugin
            self.logger.info(f"Plugin '{plugin_name}' registered successfully")
        else:
            self.logger.error(f"Failed to initialize plugin '{plugin_name}'")
            raise RuntimeError(f"Plugin '{plugin_name}' initialization failed")
    
    def load_plugin_from_module(self, module_path: str, plugin_class_name: str):
        """
        Load plugin from a Python module.
        
        Args:
            module_path: Python module path (e.g., 'plugins.my_plugin')
            plugin_class_name: Plugin class name
        """
        try:
            module = importlib.import_module(module_path)
            plugin_class = getattr(module, plugin_class_name)
            
            if not issubclass(plugin_class, IPlugin):
                raise TypeError(f"'{plugin_class_name}' is not a valid plugin class")
            
            plugin = plugin_class()
            self.register_plugin(plugin)
        except Exception as e:
            self.logger.error(f"Failed to load plugin from {module_path}: {str(e)}")
            raise
    
    def load_plugins_from_directory(self, directory: Path):
        """
        Load all plugins from a directory.
        
        Args:
            directory: Directory containing plugin modules
        """
        if not directory.exists():
            self.logger.warning(f"Plugin directory does not exist: {directory}")
            return
        
        for file_path in directory.glob("*.py"):
            if file_path.name.startswith("_"):
                continue
            
            module_name = file_path.stem
            try:
                # Try to find plugin class in module
                spec = importlib.util.spec_from_file_location(module_name, file_path)
                if spec and spec.loader:
                    module = importlib.util.module_from_spec(spec)
                    spec.loader.exec_module(module)
                    
                    # Find all IPlugin subclasses
                    for name, obj in inspect.getmembers(module, inspect.isclass):
                        if (issubclass(obj, IPlugin) and 
                            obj is not IPlugin and 
                            obj.__module__ == module.__name__):
                            plugin = obj()
                            self.register_plugin(plugin)
                            break
            except Exception as e:
                self.logger.warning(f"Failed to load plugin from {file_path}: {str(e)}")
    
    def get_plugin(self, name: str) -> Optional[IPlugin]:
        """
        Get a plugin by name.
        
        Args:
            name: Plugin name
            
        Returns:
            Plugin instance or None if not found
        """
        return self._plugins.get(name)
    
    def list_plugins(self) -> List[str]:
        """
        List all registered plugin names.
        
        Returns:
            List of plugin names
        """
        return list(self._plugins.keys())
    
    def unload_plugin(self, name: str):
        """
        Unload a plugin.
        
        Args:
            name: Plugin name
        """
        if name in self._plugins:
            plugin = self._plugins[name]
            plugin.cleanup()
            del self._plugins[name]
            self.logger.info(f"Plugin '{name}' unloaded")
    
    def unload_all(self):
        """Unload all plugins."""
        for name in list(self._plugins.keys()):
            self.unload_plugin(name)


# Global plugin manager instance
plugin_manager = PluginManager()

