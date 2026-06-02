import logging
from typing import Any, Dict, Optional
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from config.settings import settings

logger = logging.getLogger(__name__)

class BaseClient:
    """
    A wrapper around requests.Session managing global headers, timeouts, and logging hooks.
    """
    def __init__(self, base_url: Optional[str] = None, token: Optional[str] = None):
        self.base_url = base_url or settings.NETBIRD_BASE_URL
        self.token = token or settings.NETBIRD_API_TOKEN
        self.session = requests.Session()
        
        self.session.headers.update({
            "Accept": "application/json",
            "Content-Type": "application/json"
        })
        
        if self.token:
            self.session.headers.update({
                "Authorization": f"Token {self.token}"
            })
            
        # Configure retry strategy for resilient testing
        retry_strategy = Retry(
            total=3,
            backoff_factor=0.3,
            status_forcelist=[500, 502, 503, 504]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    def _log_request(self, method: str, url: str, **kwargs: Any) -> None:
        logger.info(f"REQ: {method.upper()} {url}")
        if 'json' in kwargs and kwargs['json']:
            logger.debug(f"Payload: {kwargs['json']}")
        elif 'data' in kwargs and kwargs['data']:
            logger.debug(f"Payload: {kwargs['data']}")

    def _log_response(self, response: requests.Response) -> None:
        logger.info(f"RES: {response.status_code} [{response.elapsed.total_seconds()}s]")
        logger.debug(f"Body: {response.text}")

    def request(self, method: str, endpoint: str, **kwargs: Any) -> requests.Response:
        """
        Execute an HTTP request with centralized logging and default timeouts.
        """
        url = f"{self.base_url.rstrip('/')}/{endpoint.lstrip('/')}"
        
        # Apply default timeout from settings if not explicitly provided
        kwargs.setdefault('timeout', settings.TIMEOUT)

        self._log_request(method, url, **kwargs)
        
        response = self.session.request(method, url, **kwargs)
        
        self._log_response(response)
        return response

    def get(self, endpoint: str, **kwargs: Any) -> requests.Response:
        return self.request("GET", endpoint, **kwargs)

    def post(self, endpoint: str, **kwargs: Any) -> requests.Response:
        return self.request("POST", endpoint, **kwargs)

    def put(self, endpoint: str, **kwargs: Any) -> requests.Response:
        return self.request("PUT", endpoint, **kwargs)

    def delete(self, endpoint: str, **kwargs: Any) -> requests.Response:
        return self.request("DELETE", endpoint, **kwargs)
