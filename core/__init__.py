# Core package - Generic architecture components
"""
Generic architecture components for extensible framework design.

This package provides:
- Factory Pattern: ComponentFactory, SingletonFactory
- Service Registry: ServiceRegistry
- Plugin System: PluginManager, IPlugin
- Strategy Pattern: StrategyContext, StrategyRegistry
- Adapter Pattern: AdapterRegistry
- Component Pattern: ComponentManager, BaseComponent
"""

from core.factory import BaseFactory, ComponentFactory, SingletonFactory
from core.registry import ServiceRegistry, service_registry
from core.plugin import IPlugin, PluginManager, plugin_manager
from core.strategy import IStrategy, StrategyContext, StrategyRegistry
from core.adapter import IAdapter, AdapterRegistry, adapter_registry
from core.component import IComponent, BaseComponent, ComponentManager, component_manager

__all__ = [
    # Factory
    'BaseFactory',
    'ComponentFactory',
    'SingletonFactory',
    # Registry
    'ServiceRegistry',
    'service_registry',
    # Plugin
    'IPlugin',
    'PluginManager',
    'plugin_manager',
    # Strategy
    'IStrategy',
    'StrategyContext',
    'StrategyRegistry',
    # Adapter
    'IAdapter',
    'AdapterRegistry',
    'adapter_registry',
    # Component
    'IComponent',
    'BaseComponent',
    'ComponentManager',
    'component_manager',
]
