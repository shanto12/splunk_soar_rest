import requests
import logging
from typing import Optional, Dict, Any
from .endpoints.containers import ContainerEndpoint
from .endpoints.artifacts import ArtifactEndpoint
from .endpoints.playbooks import PlaybookEndpoint
from .endpoints.actions import ActionEndpoint
from .endpoints.lists import ListEndpoint
from .endpoints.notes import NoteEndpoint
from .endpoints.vault import VaultEndpoint
from .endpoints.workbooks import WorkbookEndpoint
from .endpoints.assets import AssetEndpoint
from .endpoints.users import UserEndpoint
from .endpoints.administration import AdministrationEndpoint
from .endpoints.roles import RoleEndpoint
from .endpoints.system import SystemEndpoint, UserSettingsEndpoint
from .endpoints.audit import AuditEndpoint
from .endpoints.advanced import (AggregationEndpoint, ApprovalEndpoint, 
                                  IndicatorEndpoint, EvidenceEndpoint, SearchEndpoint)
from .endpoints.integration import (AppEndpoint, CEFEndpoint, CustomFunctionEndpoint)
from .endpoints.system_advanced import (ClusteringEndpoint, FeatureFlagEndpoint,
                                         TenantEndpoint, NotificationEndpoint, SeverityEndpoint,
                                         SCMEndpoint, StatusEndpoint, WarmStandbyEndpoint)
from .exceptions import (
    SoarAPIError, SoarAuthenticationError, SoarAuthorizationError,
    SoarNotFoundError, SoarValidationError, SoarServerError,
    SoarConnectionError, SoarTimeoutError
)
from .rate_limiter import RateLimiter

# Set up logging
logger = logging.getLogger(__name__)


class SoarClient:
    """
    A client for interacting with the Splunk SOAR REST API.
    """

    def __init__(
        self, 
        url: str, 
        username: Optional[str] = None, 
        password: Optional[str] = None, 
        token: Optional[str] = None, 
        verify: bool = True,
        timeout: int = 30,
        max_retries: int = 3,
        backoff_factor: float = 1.0,
        rate_limit: float = 0,  # 0 = no rate limiting
        read_only: bool = False  # NEW: Read-only mode for safe debugging
    ):
        """
        Initialize the SoarClient.

        Args:
            url (str): The base URL of the Splunk SOAR instance.
            username (str, optional): The username for Basic Auth.
            password (str, optional): The password for Basic Auth.
            token (str, optional): The automation token for Token Auth.
            verify (bool, optional): Whether to verify SSL certificates. Defaults to True.
            timeout (int, optional): Request timeout in seconds. Defaults to 30.
            max_retries (int, optional): Maximum number of retry attempts. Defaults to 3.
            backoff_factor (float, optional): Backoff factor for retries. Defaults to 1.0.
            rate_limit (float, optional): Maximum API calls per second. 0 = no limit. Defaults to 0.
            read_only (bool, optional): Enable read-only mode (blocks all write operations). Defaults to False.
        """
        self.base_url = url.rstrip('/')
        self.session = requests.Session()
        self.session.verify = verify
        self.timeout = timeout
        self.read_only = read_only  # Store read-only mode
        
        # Initialize rate limiter
        self.rate_limiter = RateLimiter(calls_per_second=rate_limit)

        # Configure retry strategy with exponential backoff
        from requests.adapters import HTTPAdapter
        from urllib3.util.retry import Retry
        
        retry_strategy = Retry(
            total=max_retries,
            backoff_factor=backoff_factor,
            status_forcelist=[429, 500, 502, 503, 504],  # Retry on these status codes
            allowed_methods=["HEAD", "GET", "PUT", "DELETE", "OPTIONS", "TRACE", "POST", "PATCH"]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

        if token:
            self.session.headers.update({'ph-auth-token': token})
            logger.info("Initialized SOAR client with token authentication")
        elif username and password:
            self.session.auth = (username, password)
            logger.info(f"Initialized SOAR client with basic auth for user: {username}")
        else:
            raise ValueError("Either (username, password) or token must be provided.")

        logger.info(f"Retry strategy: max_retries={max_retries}, backoff_factor={backoff_factor}")
        if rate_limit > 0:
            logger.info(f"Rate limiting enabled: {rate_limit} calls/second")
        if read_only:
            logger.warning("⚠️  READ-ONLY MODE ENABLED - All write operations will be blocked")

        # Initialize core endpoints
        self.containers = ContainerEndpoint(self)
        self.artifacts = ArtifactEndpoint(self)
        self.playbooks = PlaybookEndpoint(self)
        self.actions = ActionEndpoint(self)
        
        # Initialize high-priority endpoints
        self.lists = ListEndpoint(self)
        self.notes = NoteEndpoint(self)
        self.vault = VaultEndpoint(self)
        self.workbooks = WorkbookEndpoint(self)
        self.assets = AssetEndpoint(self)
        self.users = UserEndpoint(self)
        
        # Initialize management endpoints
        self.administration = AdministrationEndpoint(self)
        self.roles = RoleEndpoint(self)
        self.system = SystemEndpoint(self)
        self.user_settings = UserSettingsEndpoint(self)
        self.audit = AuditEndpoint(self)
        
        # Initialize advanced feature endpoints
        self.aggregation = AggregationEndpoint(self)
        self.approvals = ApprovalEndpoint(self)
        self.indicators = IndicatorEndpoint(self)
        self.evidence = EvidenceEndpoint(self)
        self.search = SearchEndpoint(self)
        
        # Initialize integration endpoints
        self.apps = AppEndpoint(self)
        self.cef = CEFEndpoint(self)
        self.custom_functions = CustomFunctionEndpoint(self)
        
        # Initialize system-level endpoints
        self.clustering = ClusteringEndpoint(self)
        self.feature_flags = FeatureFlagEndpoint(self)
        self.tenants = TenantEndpoint(self)
        self.notifications = NotificationEndpoint(self)
        self.severity = SeverityEndpoint(self)
        self.scm = SCMEndpoint(self)
        self.status = StatusEndpoint(self)
        self.warm_standby = WarmStandbyEndpoint(self)

    def paginate(self, endpoint: str, page_size: int = 100, max_pages: int = None, **kwargs):
        """
        Auto-paginate through all results from an endpoint.

        Args:
            endpoint (str): The API endpoint to paginate.
            page_size (int): Number of results per page. Defaults to 100.
            max_pages (int, optional): Maximum number of pages to fetch. None for all pages.
            **kwargs: Additional query parameters.

        Yields:
            Dict[str, Any]: Individual items from the paginated results.

        Example:
            for container in client.paginate('/rest/container', page_size=50):
                print(container['name'])
        """
        page = 0
        total_fetched = 0
        
        while True:
            # Check if we've reached max_pages
            if max_pages and page >= max_pages:
                break
            
            # Fetch current page
            params = {
                'page_size': page_size,
                'page': page,
                **kwargs
            }
            
            logger.debug(f"Fetching page {page} from {endpoint}")
            result = self.get(endpoint, params=params)
            
            # Handle both dict and list responses
            if isinstance(result, dict):
                data = result.get('data', [])
                count = result.get('count', 0)
            elif isinstance(result, list):
                data = result
                count = len(result)
            else:
                break
            
            # Yield individual items
            for item in data:
                yield item
                total_fetched += 1
            
            # Check if we've fetched all items
            if not data or total_fetched >= count:
                break
            
            # Check if this was the last page
            if len(data) < page_size:
                break
            
            page += 1
        
        logger.debug(f"Pagination complete: fetched {total_fetched} items")

    def _request(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """
        Internal method to handle API requests.

        Args:
            method (str): The HTTP method (GET, POST, PUT, PATCH, DELETE).
            endpoint (str): The API endpoint (e.g., '/rest/container').
            **kwargs: Additional arguments passed to requests.request.

        Returns:
            Dict[str, Any]: The JSON response from the API.

        Raises:
            SoarAPIError: If the request fails.
        """
        url = f"{self.base_url}{endpoint}"
        
        # Set timeout if not provided
        if 'timeout' not in kwargs:
            kwargs['timeout'] = self.timeout
        
        # Apply rate limiting
        self.rate_limiter.wait()
        
        logger.debug(f"{method} {url}")
        
        try:
            response = self.session.request(method, url, **kwargs)
        except requests.exceptions.Timeout as e:
            logger.error(f"Request timeout: {url}")
            raise SoarTimeoutError(f"Request timed out after {self.timeout}s: {url}")
        except requests.exceptions.ConnectionError as e:
            logger.error(f"Connection error: {url}")
            raise SoarConnectionError(f"Failed to connect to SOAR instance: {url}")
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed: {e}")
            raise SoarAPIError(f"Request failed: {str(e)}")
        
        # Handle HTTP errors with custom exceptions
        try:
            response.raise_for_status()
        except requests.HTTPError as e:
            # Try to parse error message from JSON response
            error_message = str(e)
            try:
                error_data = response.json()
                if 'message' in error_data:
                    error_message = f"{error_message} - {error_data['message']}"
            except (ValueError, KeyError):
                pass
            
            # Raise specific exceptions based on status code
            if response.status_code == 401:
                logger.error(f"Authentication failed: {url}")
                raise SoarAuthenticationError(error_message, response)
            elif response.status_code == 403:
                logger.error(f"Authorization failed: {url}")
                raise SoarAuthorizationError(error_message, response)
            elif response.status_code == 404:
                logger.debug(f"Resource not found: {url}")
                raise SoarNotFoundError(error_message, response)
            elif response.status_code == 400:
                logger.error(f"Validation error: {url}")
                raise SoarValidationError(error_message, response)
            elif response.status_code >= 500:
                logger.error(f"Server error: {url}")
                raise SoarServerError(error_message, response)
            else:
                logger.error(f"HTTP error: {url}")
                raise SoarAPIError(error_message, response)
        
        # Parse JSON response
        try:
            result = response.json()
            logger.debug(f"Response received: {len(str(result))} bytes")
            return result
        except ValueError as e:
            logger.error(f"Invalid JSON response from {url}")
            raise SoarAPIError(f"Invalid JSON response: {response.text[:200]}")

    def get(self, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Make a GET request."""
        return self._request('GET', endpoint, **kwargs)

    def post(self, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Make a POST request."""
        if self.read_only:
            raise PermissionError(
                "❌ READ-ONLY MODE: POST requests are blocked. "
                "Initialize client with read_only=False to enable write operations."
            )
        return self._request('POST', endpoint, **kwargs)

    def put(self, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Make a PUT request."""
        if self.read_only:
            raise PermissionError(
                "❌ READ-ONLY MODE: PUT requests are blocked. "
                "Initialize client with read_only=False to enable write operations."
            )
        return self._request('PUT', endpoint, **kwargs)

    def patch(self, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Make a PATCH request."""
        if self.read_only:
            raise PermissionError(
                "❌ READ-ONLY MODE: PATCH requests are blocked. "
                "Initialize client with read_only=False to enable write operations."
            )
        return self._request('PATCH', endpoint, **kwargs)

    def delete(self, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Make a DELETE request."""
        if self.read_only:
            raise PermissionError(
                "❌ READ-ONLY MODE: DELETE requests are blocked. "
                "Initialize client with read_only=False to enable write operations."
            )
        return self._request('DELETE', endpoint, **kwargs)

    def __enter__(self):
        """
        Enter context manager.
        
        Returns:
            SoarClient: The client instance.
        
        Example:
            with SoarClient(url='...', token='...') as client:
                containers = client.containers.list()
        """
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """
        Exit context manager and close session.
        
        Args:
            exc_type: Exception type if an exception occurred.
            exc_val: Exception value if an exception occurred.
            exc_tb: Exception traceback if an exception occurred.
        
        Returns:
            bool: False to propagate exceptions, True to suppress.
        """
        self.session.close()
        logger.info("SOAR client session closed")
        return False  # Don't suppress exceptions
