"""
API Client Utility
Follows Single Responsibility Principle - handles API interactions only
"""
import requests
from typing import Dict, Any, Optional
from config.environment_config import EnvironmentConfig
from utils.logger import Logger


class APIClient:
    """
    API client for making HTTP requests.
    Follows Single Responsibility Principle - handles API calls only.
    """
    
    def __init__(self, config: EnvironmentConfig = None):
        """
        Initialize API client.
        
        Args:
            config: Environment configuration instance
        """
        self.config = config or EnvironmentConfig()
        self.logger = Logger().get_logger()
        self.base_url = self.config.get('app.api_url')
        self.timeout = self.config.get('timeouts.api', 10000)
        self.session = requests.Session()
        
        # Set default headers
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
    
    def _get_url(self, endpoint: str) -> str:
        """
        Construct full URL from endpoint.
        
        Args:
            endpoint: API endpoint path
            
        Returns:
            Full URL
        """
        endpoint = endpoint.lstrip('/')
        return f"{self.base_url}/{endpoint}"
    
    def get(self, endpoint: str, params: Optional[Dict[str, Any]] = None, 
            headers: Optional[Dict[str, str]] = None) -> requests.Response:
        """
        Make GET request.
        
        Args:
            endpoint: API endpoint
            params: Query parameters
            headers: Optional headers
            
        Returns:
            Response object
        """
        url = self._get_url(endpoint)
        self.logger.info(f"GET {url}")
        
        request_headers = self.session.headers.copy()
        if headers:
            request_headers.update(headers)
        
        response = self.session.get(url, params=params, headers=request_headers, timeout=self.timeout)
        self.logger.debug(f"Response status: {response.status_code}")
        return response
    
    def post(self, endpoint: str, data: Optional[Dict[str, Any]] = None,
             json: Optional[Dict[str, Any]] = None, headers: Optional[Dict[str, str]] = None) -> requests.Response:
        """
        Make POST request.
        
        Args:
            endpoint: API endpoint
            data: Form data
            json: JSON data
            headers: Optional headers
            
        Returns:
            Response object
        """
        url = self._get_url(endpoint)
        self.logger.info(f"POST {url}")
        
        request_headers = self.session.headers.copy()
        if headers:
            request_headers.update(headers)
        
        response = self.session.post(url, data=data, json=json, headers=request_headers, timeout=self.timeout)
        self.logger.debug(f"Response status: {response.status_code}")
        return response
    
    def put(self, endpoint: str, data: Optional[Dict[str, Any]] = None,
            json: Optional[Dict[str, Any]] = None, headers: Optional[Dict[str, str]] = None) -> requests.Response:
        """
        Make PUT request.
        
        Args:
            endpoint: API endpoint
            data: Form data
            json: JSON data
            headers: Optional headers
            
        Returns:
            Response object
        """
        url = self._get_url(endpoint)
        self.logger.info(f"PUT {url}")
        
        request_headers = self.session.headers.copy()
        if headers:
            request_headers.update(headers)
        
        response = self.session.put(url, data=data, json=json, headers=request_headers, timeout=self.timeout)
        self.logger.debug(f"Response status: {response.status_code}")
        return response
    
    def delete(self, endpoint: str, headers: Optional[Dict[str, str]] = None) -> requests.Response:
        """
        Make DELETE request.
        
        Args:
            endpoint: API endpoint
            headers: Optional headers
            
        Returns:
            Response object
        """
        url = self._get_url(endpoint)
        self.logger.info(f"DELETE {url}")
        
        request_headers = self.session.headers.copy()
        if headers:
            request_headers.update(headers)
        
        response = self.session.delete(url, headers=request_headers, timeout=self.timeout)
        self.logger.debug(f"Response status: {response.status_code}")
        return response
    
    def set_auth_token(self, token: str):
        """
        Set authentication token.
        
        Args:
            token: Authentication token
        """
        self.session.headers.update({'Authorization': f'Bearer {token}'})
    
    def clear_auth(self):
        """Clear authentication headers."""
        if 'Authorization' in self.session.headers:
            del self.session.headers['Authorization']

