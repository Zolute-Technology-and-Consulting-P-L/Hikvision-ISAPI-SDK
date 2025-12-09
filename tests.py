"""
Unit tests for Hikvision ISAPI SDK

Run with: python -m pytest tests/
"""

import pytest
import xml.etree.ElementTree as ET
from unittest.mock import Mock, patch, MagicMock

from hikvision_sdk import HikvisionClient, DeviceInfo, Channel
from hikvision_sdk.parser import XMLParser
from hikvision_sdk.models import APIResponse


class TestXMLParser:
    """Tests for XML parser"""
    
    def test_parse_device_info(self):
        """Test parsing device info XML"""
        xml_data = """<?xml version="1.0"?>
<Device>
    <deviceName>NVR-Test</deviceName>
    <deviceID>123456</deviceID>
    <model>DS-7616NI-K2</model>
    <serialNumber>SN123456</serialNumber>
    <firmwareVersion>V4.42.100</firmwareVersion>
    <hardwareVersion>DS-7616NI-K2</hardwareVersion>
    <manufacturer>Hikvision</manufacturer>
    <macAddress>00:11:22:33:44:55</macAddress>
    <ipv4Address>192.168.1.100</ipv4Address>
    <channelNumber>16</channelNumber>
</Device>"""
        
        device = XMLParser.parse_device_info(xml_data)
        
        assert isinstance(device, DeviceInfo)
        assert device.device_name == "NVR-Test"
        assert device.device_id == "123456"
        assert device.model == "DS-7616NI-K2"
        assert device.serial_number == "SN123456"
        assert device.channels == 16
        assert device.mac_address == "00:11:22:33:44:55"
    
    def test_parse_channels(self):
        """Test parsing channels XML"""
        xml_data = """<?xml version="1.0"?>
<InputProxyChannelList>
    <InputProxyChannel>
        <id>1</id>
        <name>Front Door</name>
        <enabled>true</enabled>
        <streamType>video</streamType>
        <properties>
            <resolution>2560x1920</resolution>
        </properties>
    </InputProxyChannel>
    <InputProxyChannel>
        <id>2</id>
        <name>Back Door</name>
        <enabled>false</enabled>
        <streamType>video</streamType>
    </InputProxyChannel>
</InputProxyChannelList>"""
        
        channels = XMLParser.parse_channels(xml_data)
        
        assert len(channels) == 2
        assert channels[0].channel_id == "1"
        assert channels[0].channel_name == "Front Door"
        assert channels[0].enabled == True
        assert channels[0].resolution == "2560x1920"
        assert channels[1].enabled == False
    
    def test_parse_invalid_xml(self):
        """Test parsing invalid XML"""
        invalid_xml = "<broken>"
        
        with pytest.raises(ValueError):
            XMLParser.parse_device_info(invalid_xml)


class TestDeviceInfo:
    """Tests for DeviceInfo model"""
    
    def test_device_info_creation(self):
        """Test creating DeviceInfo object"""
        device = DeviceInfo(
            device_name="Test",
            model="DS-7616NI-K2",
            channels=16
        )
        
        assert device.device_name == "Test"
        assert device.model == "DS-7616NI-K2"
        assert device.channels == 16
    
    def test_device_info_to_dict(self):
        """Test converting DeviceInfo to dictionary"""
        device = DeviceInfo(
            device_name="Test",
            model="DS-7616NI-K2",
            channels=16
        )
        
        data_dict = device.to_dict()
        
        assert isinstance(data_dict, dict)
        assert data_dict['device_name'] == "Test"
        assert data_dict['model'] == "DS-7616NI-K2"
        assert data_dict['channels'] == 16
    
    def test_device_info_str(self):
        """Test string representation"""
        device = DeviceInfo(
            device_name="Test",
            model="DS-7616NI-K2"
        )
        
        str_repr = str(device)
        assert "Test" in str_repr
        assert "DS-7616NI-K2" in str_repr


class TestChannel:
    """Tests for Channel model"""
    
    def test_channel_creation(self):
        """Test creating Channel object"""
        channel = Channel(
            channel_id="1",
            channel_name="Front Door",
            enabled=True
        )
        
        assert channel.channel_id == "1"
        assert channel.channel_name == "Front Door"
        assert channel.enabled == True
    
    def test_channel_to_dict(self):
        """Test converting Channel to dictionary"""
        channel = Channel(
            channel_id="1",
            channel_name="Front Door",
            resolution="2560x1920"
        )
        
        data_dict = channel.to_dict()
        
        assert isinstance(data_dict, dict)
        assert data_dict['channel_id'] == "1"
        assert data_dict['channel_name'] == "Front Door"
        assert data_dict['resolution'] == "2560x1920"


class TestAPIResponse:
    """Tests for APIResponse model"""
    
    def test_success_response(self):
        """Test successful API response"""
        response = APIResponse(
            success=True,
            status_code=200,
            data={"test": "data"}
        )
        
        assert response.success == True
        assert response.status_code == 200
        assert response.data == {"test": "data"}
        assert response.error_message is None
    
    def test_error_response(self):
        """Test error API response"""
        response = APIResponse(
            success=False,
            status_code=401,
            error_message="Authentication failed"
        )
        
        assert response.success == False
        assert response.status_code == 401
        assert response.error_message == "Authentication failed"


@patch('hikvision_sdk.client.requests.Session')
class TestHikvisionClient:
    """Tests for HikvisionClient"""
    
    def test_client_initialization(self, mock_session):
        """Test client initialization"""
        client = HikvisionClient(
            host="192.168.1.100",
            port=80,
            username="admin",
            password="12345"
        )
        
        assert client.host == "192.168.1.100"
        assert client.port == 80
        assert client.username == "admin"
        assert client.password == "12345"
        assert client.is_connected() == False
    
    def test_client_connect(self, mock_session_class):
        """Test client connection"""
        # Mock the session and response
        mock_session = MagicMock()
        mock_session_class.return_value = mock_session
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = """<?xml version="1.0"?>
<Device>
    <deviceName>Test</deviceName>
    <channelNumber>4</channelNumber>
</Device>"""
        mock_session.get.return_value = mock_response
        
        client = HikvisionClient(host="192.168.1.100")
        response = client.connect()
        
        assert response.success == True
        assert client.is_connected() == True
    
    def test_client_disconnect(self, mock_session_class):
        """Test client disconnection"""
        mock_session = MagicMock()
        mock_session_class.return_value = mock_session
        
        client = HikvisionClient(host="192.168.1.100")
        client._connected = True
        client.disconnect()
        
        assert client.is_connected() == False
        mock_session.close.assert_called_once()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
