"""
Hikvision ISAPI Client
Main client for interacting with Hikvision NVR/DVR devices
"""

import requests
from requests.auth import HTTPDigestAuth
from typing import Optional, List, Dict, Any
from urllib.parse import urljoin
import logging

from .models import DeviceInfo, Channel, APIResponse
from .parser import XMLParser


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class HikvisionClient:
    """
    Client for communicating with Hikvision ISAPI
    
    Provides independent methods for each ISAPI endpoint:
    - Device information retrieval
    - Channel/input proxy management  
    - HTTP Digest Authentication
    
    Each method directly calls the ISAPI endpoint and converts XML to objects
    """
    
    # ISAPI Endpoints
    ENDPOINTS = {
        'device_info': '/ISAPI/System/deviceinfo',
        'channels': '/ISAPI/ContentMgmt/InputProxy/channels',
        'system_time': '/ISAPI/System/time',
        'users': '/ISAPI/Security/users',
        'video_sources': '/ISAPI/ContentMgmt/inputProxy/videoSources',
    }
    
    def __init__(
        self,
        host: str,
        port: int = 80,
        username: str = "admin",
        password: str = "12345",
        timeout: int = 30,
        verify_ssl: bool = False,
        use_https: bool = False
    ):
        """
        Initialize Hikvision ISAPI Client
        
        Args:
            host: Device hostname or IP address
            port: HTTP/HTTPS port (default: 80)
            username: Authentication username (default: admin)
            password: Authentication password (default: 12345)
            timeout: Request timeout in seconds (default: 30)
            verify_ssl: Verify SSL certificate (default: False)
            use_https: Use HTTPS instead of HTTP (default: False)
        """
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self.timeout = timeout
        self.verify_ssl = verify_ssl
        self.use_https = use_https
        self.protocol = "https" if use_https else "http"
        self.base_url = f"{self.protocol}://{host}:{port}"
        self._session = None
    
    def _get_session(self) -> requests.Session:
        """
        Get or create HTTP session with digest authentication
        
        Returns:
            Requests session object
        """
        if self._session is None:
            self._session = requests.Session()
            self._session.auth = HTTPDigestAuth(self.username, self.password)
            self._session.verify = self.verify_ssl
        return self._session
    
    def _make_request(self, endpoint: str, method: str = "GET", data: Optional[str] = None) -> APIResponse:
        """
        Make HTTP request to ISAPI endpoint
        
        Args:
            endpoint: API endpoint path (e.g., '/ISAPI/System/deviceinfo')
            method: HTTP method (GET, POST, PUT, DELETE)
            data: Request body for POST/PUT requests
            
        Returns:
            APIResponse with status and raw XML response
        """
        try:
            session = self._get_session()
            url = urljoin(self.base_url, endpoint)
            
            logger.debug(f"{method} request to {url}")
            
            if method == "GET":
                response = session.get(url, timeout=self.timeout)
            elif method == "POST":
                response = session.post(url, data=data, timeout=self.timeout, 
                                      headers={'Content-Type': 'application/xml'})
            elif method == "PUT":
                response = session.put(url, data=data, timeout=self.timeout,
                                     headers={'Content-Type': 'application/xml'})
            elif method == "DELETE":
                response = session.delete(url, timeout=self.timeout)
            else:
                return APIResponse(
                    success=False,
                    status_code=0,
                    error_message=f"Unsupported HTTP method: {method}"
                )
            
            if response.status_code in [200, 201]:
                return APIResponse(
                    success=True,
                    status_code=response.status_code,
                    raw_response=response.text
                )
            else:
                error_msg = f"HTTP {response.status_code}"
                if response.text:
                    error_msg += f": {response.text[:200]}"
                return APIResponse(
                    success=False,
                    status_code=response.status_code,
                    error_message=error_msg,
                    raw_response=response.text
                )
                
        except requests.exceptions.Timeout:
            error_msg = f"Request timeout after {self.timeout}s to {endpoint}"
            logger.error(error_msg)
            return APIResponse(
                success=False,
                status_code=0,
                error_message=error_msg
            )
        except requests.exceptions.ConnectionError as e:
            error_msg = f"Connection error to {self.host}: {str(e)}"
            logger.error(error_msg)
            return APIResponse(
                success=False,
                status_code=0,
                error_message=error_msg
            )
        except requests.exceptions.RequestException as e:
            error_msg = f"Request error: {str(e)}"
            logger.error(error_msg)
            return APIResponse(
                success=False,
                status_code=0,
                error_message=error_msg
            )
    
    # ============ INDEPENDENT METHODS FOR EACH ISAPI ENDPOINT ============
    
    def get_device_info(self) -> APIResponse:
        """
        Get device information from ISAPI/System/deviceinfo endpoint
        
        Directly calls: curl --location 'http://host:port/ISAPI/System/deviceinfo'
        Converts XML response to DeviceInfo object
        
        Returns:
            APIResponse with DeviceInfo object in data field
            
        Example:
            response = client.get_device_info()
            if response.success:
                device: DeviceInfo = response.data
                print(f"Device: {device.device_name}")
                print(f"Model: {device.model}")
                print(f"Channels: {device.channels}")
        """
        logger.info("Calling GET /ISAPI/System/deviceinfo")
        
        # Make API call
        response = self._make_request(self.ENDPOINTS['device_info'])
        
        if not response.success:
            logger.error(f"Failed to get device info: {response.error_message}")
            return response
        
        try:
            # Parse XML response to DeviceInfo object
            device_info = XMLParser.parse_device_info(response.raw_response)
            response.data = device_info
            logger.info(f"Device info retrieved: {device_info}")
            return response
            
        except Exception as e:
            logger.error(f"Error parsing device info: {str(e)}")
            return APIResponse(
                success=False,
                status_code=response.status_code,
                error_message=f"Failed to parse device info: {str(e)}",
                raw_response=response.raw_response
            )
    
    def get_channels(self) -> APIResponse:
        """
        Get all input channels/cameras from ISAPI/ContentMgmt/InputProxy/channels endpoint
        
        Directly calls: curl --location 'http://host:port/ISAPI/ContentMgmt/InputProxy/channels'
        Converts XML response to list of Channel objects
        
        Returns:
            APIResponse with list of Channel objects in data field
            
        Example:
            response = client.get_channels()
            if response.success:
                for channel in response.data:
                    print(f"Channel {channel.channel_id}: {channel.channel_name}")
                    print(f"  Enabled: {channel.enabled}")
        """
        logger.info("Calling GET /ISAPI/ContentMgmt/InputProxy/channels")
        
        # Make API call
        response = self._make_request(self.ENDPOINTS['channels'])
        
        if not response.success:
            logger.error(f"Failed to get channels: {response.error_message}")
            return response
        
        try:
            # Parse XML response to Channel objects
            channels = XMLParser.parse_channels(response.raw_response)
            response.data = channels
            logger.info(f"Retrieved {len(channels)} channel(s)")
            return response
            
        except Exception as e:
            logger.error(f"Error parsing channels: {str(e)}")
            return APIResponse(
                success=False,
                status_code=response.status_code,
                error_message=f"Failed to parse channels: {str(e)}",
                raw_response=response.raw_response
            )
    
    def get_system_time(self) -> APIResponse:
        """
        Get system time from ISAPI/System/time endpoint
        
        Directly calls: curl --location 'http://host:port/ISAPI/System/time'
        Converts XML response to dictionary
        
        Returns:
            APIResponse with time information as dictionary
            
        Example:
            response = client.get_system_time()
            if response.success:
                time_info = response.data
                print(f"Time: {time_info}")
        """
        logger.info("Calling GET /ISAPI/System/time")
        
        response = self._make_request(self.ENDPOINTS['system_time'])
        
        if not response.success:
            logger.error(f"Failed to get system time: {response.error_message}")
            return response
        
        try:
            time_data = XMLParser.parse_xml(response.raw_response)
            response.data = time_data
            logger.info(f"System time retrieved: {time_data}")
            return response
            
        except Exception as e:
            logger.error(f"Error parsing system time: {str(e)}")
            return APIResponse(
                success=False,
                status_code=response.status_code,
                error_message=f"Failed to parse system time: {str(e)}",
                raw_response=response.raw_response
            )
    
    def get_users(self) -> APIResponse:
        """
        Get list of users from ISAPI/Security/users endpoint
        
        Directly calls: curl --location 'http://host:port/ISAPI/Security/users'
        Converts XML response to dictionary
        
        Returns:
            APIResponse with users information as dictionary
            
        Example:
            response = client.get_users()
            if response.success:
                users = response.data
                print(f"Users: {users}")
        """
        logger.info("Calling GET /ISAPI/Security/users")
        
        response = self._make_request(self.ENDPOINTS['users'])
        
        if not response.success:
            logger.error(f"Failed to get users: {response.error_message}")
            return response
        
        try:
            users_data = XMLParser.parse_xml(response.raw_response)
            response.data = users_data
            logger.info(f"Users retrieved")
            return response
            
        except Exception as e:
            logger.error(f"Error parsing users: {str(e)}")
            return APIResponse(
                success=False,
                status_code=response.status_code,
                error_message=f"Failed to parse users: {str(e)}",
                raw_response=response.raw_response
            )
    
    def get_video_sources(self) -> APIResponse:
        """
        Get video sources from ISAPI/ContentMgmt/InputProxy/videoSources endpoint
        
        Directly calls: curl --location 'http://host:port/ISAPI/ContentMgmt/InputProxy/videoSources'
        Converts XML response to dictionary
        
        Returns:
            APIResponse with video sources information as dictionary
            
        Example:
            response = client.get_video_sources()
            if response.success:
                sources = response.data
                print(f"Video sources: {sources}")
        """
        logger.info("Calling GET /ISAPI/ContentMgmt/InputProxy/videoSources")
        
        response = self._make_request(self.ENDPOINTS['video_sources'])
        
        if not response.success:
            logger.error(f"Failed to get video sources: {response.error_message}")
            return response
        
        try:
            sources_data = XMLParser.parse_xml(response.raw_response)
            response.data = sources_data
            logger.info(f"Video sources retrieved")
            return response
            
        except Exception as e:
            logger.error(f"Error parsing video sources: {str(e)}")
            return APIResponse(
                success=False,
                status_code=response.status_code,
                error_message=f"Failed to parse video sources: {str(e)}",
                raw_response=response.raw_response
            )
    
    # ============ CONNECTION MANAGEMENT ============
    
    def connect(self) -> APIResponse:
        """
        Test connection to device by calling get_device_info
        
        Returns:
            APIResponse with connection status
        """
        logger.info(f"Testing connection to {self.host}:{self.port}")
        
        # Test connection by getting device info
        response = self.get_device_info()
        
        if response.success:
            logger.info("✓ Connection successful")
            return APIResponse(
                success=True,
                status_code=200,
                data={"message": "Connected successfully"},
                error_message=None
            )
        else:
            logger.error(f"✗ Connection failed: {response.error_message}")
            return response
    
    def disconnect(self) -> None:
        """Close the connection and clean up resources"""
        if self._session:
            self._session.close()
            self._session = None
            logger.info("Disconnected from device")
    
    def is_connected(self) -> bool:
        """
        Check if session exists (device may not be reachable)
        
        Returns:
            True if session has been initialized
        """
        return self._session is not None
    
    # ============ CONTEXT MANAGER ============
    
    def __enter__(self):
        """Context manager entry - initialize session"""
        self._get_session()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - cleanup resources"""
        self.disconnect()
