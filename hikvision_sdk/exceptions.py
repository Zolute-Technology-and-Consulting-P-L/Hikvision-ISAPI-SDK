"""
Custom exceptions for Hikvision SDK
"""


class HikvisionSDKException(Exception):
    """Base exception for Hikvision SDK"""
    pass


class ConnectionError(HikvisionSDKException):
    """Raised when connection to device fails"""
    pass


class AuthenticationError(HikvisionSDKException):
    """Raised when authentication fails"""
    pass


class APIError(HikvisionSDKException):
    """Raised when API request fails"""
    pass


class ParseError(HikvisionSDKException):
    """Raised when XML parsing fails"""
    pass
