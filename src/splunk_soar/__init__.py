"""
Splunk SOAR REST API Client
Complete Python client for Splunk SOAR with 100% API coverage.
"""

__version__ = "0.2.0"

from .client import SoarClient
from .diagnostics import ContainerDiagnostics
from .cost_tracker import CostTracker
from .conversation_manager import ConversationManager
from .exceptions import (
    SoarAPIError,
    SoarAuthenticationError,
    SoarAuthorizationError,
    SoarNotFoundError,
    SoarValidationError,
    SoarServerError,
    SoarConnectionError,
    SoarTimeoutError,
)

__all__ = [
    "SoarClient",
    "ContainerDiagnostics",
    "CostTracker",
    "ConversationManager",
    "SoarAPIError",
    "SoarAuthenticationError",
    "SoarAuthorizationError",
    "SoarNotFoundError",
    "SoarValidationError",
    "SoarServerError",
    "SoarConnectionError",
    "SoarTimeoutError",
]
