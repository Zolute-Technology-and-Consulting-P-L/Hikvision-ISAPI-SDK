"""
Hikvision ISAPI SDK
A Python SDK for Hikvision NVR/DVR devices using ISAPI
"""

__version__ = "1.0.0"
__author__ = "Hikvision SDK Contributors"

from .client import HikvisionClient
from .models import DeviceInfo, Channel

__all__ = ["HikvisionClient", "DeviceInfo", "Channel"]
