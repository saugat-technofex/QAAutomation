"""
Constants
Follows Single Responsibility Principle - defines constants only
"""
from enum import Enum


class BrowserType(Enum):
    """Browser types enum."""
    CHROMIUM = "chromium"
    FIREFOX = "firefox"
    WEBKIT = "webkit"


class Environment(Enum):
    """Environment types enum."""
    DEV = "dev"
    QA = "qa"
    UAT = "uat"
    PROD = "prod"


class Timeout:
    """Default timeout values in milliseconds."""
    SHORT = 5000
    MEDIUM = 15000
    DEFAULT = 30000
    LONG = 60000
    VERY_LONG = 120000


class StatusCode:
    """HTTP status codes."""
    OK = 200
    CREATED = 201
    NO_CONTENT = 204
    BAD_REQUEST = 400
    UNAUTHORIZED = 401
    FORBIDDEN = 403
    NOT_FOUND = 404
    INTERNAL_SERVER_ERROR = 500

