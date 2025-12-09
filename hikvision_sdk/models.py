"""
Data models for Hikvision ISAPI responses
"""

from dataclasses import dataclass, field, asdict
from typing import Optional, List, Dict, Any


@dataclass
class DeviceInfo:
    """Device information model"""
    device_name: Optional[str] = None
    device_id: Optional[str] = None
    model: Optional[str] = None
    serial_number: Optional[str] = None
    firmware_version: Optional[str] = None
    hardware_version: Optional[str] = None
    manufacturer: Optional[str] = None
    mac_address: Optional[str] = None
    ipv4_address: Optional[str] = None
    ipv6_address: Optional[str] = None
    channels: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)
    
    def __str__(self) -> str:
        return f"DeviceInfo(name={self.device_name}, model={self.model}, channels={self.channels})"


@dataclass
class Channel:
    """Channel information model"""
    channel_id: str
    channel_name: Optional[str] = None
    resolution: Optional[str] = None
    enabled: bool = True
    record_enabled: bool = False
    stream_type: Optional[str] = None
    additional_info: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'channel_id': self.channel_id,
            'channel_name': self.channel_name,
            'resolution': self.resolution,
            'enabled': self.enabled,
            'record_enabled': self.record_enabled,
            'stream_type': self.stream_type,
            'additional_info': self.additional_info
        }
    
    def __str__(self) -> str:
        return f"Channel(id={self.channel_id}, name={self.channel_name}, enabled={self.enabled})"


@dataclass
class APIResponse:
    """Generic API response wrapper"""
    success: bool
    status_code: int
    data: Optional[Any] = None
    error_message: Optional[str] = None
    raw_response: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            'success': self.success,
            'status_code': self.status_code,
            'data': self.data,
            'error_message': self.error_message
        }
