"""
Flexible Payload Manager
Simplified and flexible payload management for easy QA usage
Follows Single Responsibility Principle - handles payload management only
"""
from typing import Dict, Any, Optional, Union
from pathlib import Path
import json
import os
from utils.logger import Logger


class PayloadManager:
    """
    Flexible payload manager with simplified API.
    Supports multiple payload sources and easy access patterns.
    """
    
    def __init__(self, environment: str = None, base_dir: Path = None):
        """
        Initialize payload manager.
        
        Args:
            environment: Environment name (dev, qa, uat, prod). Defaults to ENV env var or 'dev'
            base_dir: Base directory for payloads. Defaults to payloads/environments
        """
        self.environment = environment or os.getenv('ENV', 'dev')
        self.base_dir = base_dir or Path(__file__).parent / 'environments'
        self.logger = Logger().get_logger()
        self._cache: Dict[str, Any] = {}
        self._payload_dir = self.base_dir / self.environment
    
    def get(self, payload_name: str, key: Optional[str] = None, default: Any = None) -> Any:
        """
        Get payload data - simplified API.
        
        Args:
            payload_name: Name of payload file (without .json extension)
                        Supports paths: "pages/customer_login", "features/auth", or "user_payloads"
            key: Optional key to extract from payload (supports dot notation like 'user.credentials')
            default: Default value if not found
            
        Returns:
            Payload data or specific key value
            
        Examples:
            # Get entire payload (new structure)
            payload = pm.get("pages/customer_login")
            payload = pm.get("features/auth")
            
            # Get specific key
            user = pm.get("pages/customer_login", "customer_user")
            user = pm.get("features/auth", "valid_user")
            
            # Get nested key
            email = pm.get("pages/customer_login", "customer_user.email")
            
            # Backward compatibility (old structure)
            user = pm.get("user_payloads", "valid_user")
        """
        # Load payload
        payload = self._load_payload(payload_name)
        
        # If no key specified, return entire payload
        if key is None:
            return payload
        
        # Extract value using dot notation
        return self._get_nested_value(payload, key, default)
    
    def get_user(self, user_type: str = "valid_user", payload_source: str = "features/auth") -> Dict[str, Any]:
        """
        Quick access to user payloads.
        
        Args:
            user_type: Type of user (valid_user, admin_user, invalid_user, etc.)
            payload_source: Source payload file (defaults to features/auth for backward compatibility)
            
        Returns:
            User data dictionary
        """
        # Try new structure first (features/auth)
        try:
            return self.get(payload_source, user_type, {})
        except FileNotFoundError:
            # Fallback to old structure (user_payloads)
            return self.get("user_payloads", user_type, {})
    
    def get_api_payload(self, payload_type: str) -> Dict[str, Any]:
        """
        Quick access to API payloads.
        
        Args:
            payload_type: Type of API payload (create_user, update_user, etc.)
            
        Returns:
            API payload dictionary
        """
        return self.get("api_payloads", payload_type, {})
    
    def merge(self, *payload_names: str) -> Dict[str, Any]:
        """
        Merge multiple payloads into one.
        
        Args:
            *payload_names: Names of payload files to merge
            
        Returns:
            Merged payload dictionary
        """
        merged = {}
        for name in payload_names:
            payload = self._load_payload(name)
            merged.update(payload)
        return merged
    
    def override(self, payload_name: str, **overrides: Any) -> Dict[str, Any]:
        """
        Get payload with field overrides.
        
        Args:
            payload_name: Name of payload file
            **overrides: Key-value pairs to override (supports dot notation)
            
        Returns:
            Payload with overrides applied
            
        Example:
            payload = pm.override("user_payloads", 
                                 valid_user__username="custom_user",
                                 valid_user__email="custom@example.com")
        """
        payload = self._load_payload(payload_name).copy()
        
        for key, value in overrides.items():
            # Support double underscore for nested keys
            keys = key.replace('__', '.').split('.')
            self._set_nested_value(payload, keys, value)
        
        return payload
    
    def _load_payload(self, payload_name: str) -> Dict[str, Any]:
        """
        Load payload from file with caching.
        Supports multiple locations:
        1. pages/{payload_name}.json (page-specific payloads)
        2. features/{payload_name}.json (feature-specific payloads)
        3. {payload_name}.json (root level for backward compatibility)
        
        Priority: Environment-specific > Common
        Location priority: pages > features > root
        """
        cache_key = f"{self.environment}:{payload_name}"
        
        if cache_key in self._cache:
            return self._cache[cache_key].copy()
        
        # Define search locations in priority order
        search_locations = [
            # Environment-specific locations
            (self._payload_dir / "pages" / f"{payload_name}.json", "env-specific pages"),
            (self._payload_dir / "features" / f"{payload_name}.json", "env-specific features"),
            (self._payload_dir / f"{payload_name}.json", "env-specific root"),
            # Common locations
            (self.base_dir / "common" / "pages" / f"{payload_name}.json", "common pages"),
            (self.base_dir / "common" / "features" / f"{payload_name}.json", "common features"),
            (self.base_dir / "common" / f"{payload_name}.json", "common root"),
        ]
        
        payload_file = None
        for file_path, location_type in search_locations:
            if file_path.exists():
                payload_file = file_path
                self.logger.debug(f"Loading payload from {location_type}: {payload_name}")
                break
        
        if not payload_file:
            checked_locations = [str(loc[0]) for loc in search_locations]
            raise FileNotFoundError(
                f"Payload file not found: {payload_name}.json\n"
                f"Checked locations:\n" + "\n".join(f"  - {loc}" for loc in checked_locations)
            )
        
        try:
            with open(payload_file, 'r', encoding='utf-8') as f:
                payload = json.load(f)
            
            self._cache[cache_key] = payload
            return payload.copy()
        except Exception as e:
            self.logger.error(f"Failed to load payload {payload_name}: {str(e)}")
            raise
    
    def _get_nested_value(self, data: Dict[str, Any], key: str, default: Any = None) -> Any:
        """Get nested value using dot notation."""
        keys = key.split('.')
        value = data
        
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k)
                if value is None:
                    return default
            else:
                return default
        
        return value
    
    def _set_nested_value(self, data: Dict[str, Any], keys: list, value: Any):
        """Set nested value using key list."""
        target = data
        
        for k in keys[:-1]:
            if k not in target:
                target[k] = {}
            target = target[k]
        
        target[keys[-1]] = value
    
    def clear_cache(self):
        """Clear payload cache."""
        self._cache.clear()
    
    def list_available(self) -> list:
        """
        List available payload files for current environment.
        
        Returns:
            List of available payload file names (without .json)
        """
        payloads = []
        
        # Environment-specific payloads (pages, features, root)
        if self._payload_dir.exists():
            # Pages
            pages_dir = self._payload_dir / "pages"
            if pages_dir.exists():
                payloads.extend([f"pages/{f.stem}" for f in pages_dir.glob("*.json")])
            
            # Features
            features_dir = self._payload_dir / "features"
            if features_dir.exists():
                payloads.extend([f"features/{f.stem}" for f in features_dir.glob("*.json")])
            
            # Root level (backward compatibility)
            payloads.extend([f.stem for f in self._payload_dir.glob("*.json")])
        
        # Common payloads (pages, features, root)
        common_dir = self.base_dir / "common"
        if common_dir.exists():
            # Pages
            pages_dir = common_dir / "pages"
            if pages_dir.exists():
                payloads.extend([f"pages/{f.stem}" for f in pages_dir.glob("*.json")])
            
            # Features
            features_dir = common_dir / "features"
            if features_dir.exists():
                payloads.extend([f"features/{f.stem}" for f in features_dir.glob("*.json")])
            
            # Root level (backward compatibility)
            payloads.extend([f.stem for f in common_dir.glob("*.json")])
        
        return sorted(set(payloads))
