"""
XML parser for converting ISAPI responses to Python objects
"""

import xml.etree.ElementTree as ET
from typing import Dict, Any, Optional, List
from .models import DeviceInfo, Channel


class XMLParser:
    """Parses XML responses from Hikvision ISAPI"""
    
    @staticmethod
    def _xml_to_dict(element: ET.Element) -> Dict[str, Any]:
        """
        Recursively convert XML element to dictionary
        
        Args:
            element: XML element to convert
            
        Returns:
            Dictionary representation of XML
        """
        result = {}
        
        # Add attributes if any
        if element.attrib:
            result['@attributes'] = element.attrib
        
        # Process children
        for child in element:
            child_data = XMLParser._xml_to_dict(child)
            
            if child.tag in result:
                # Convert to list if multiple children with same tag
                if not isinstance(result[child.tag], list):
                    result[child.tag] = [result[child.tag]]
                result[child.tag].append(child_data)
            else:
                result[child.tag] = child_data
        
        # If no children, use text content
        if not result and element.text:
            return element.text.strip()
        
        return result if result else None
    
    @staticmethod
    def parse_xml(xml_string: str) -> Dict[str, Any]:
        """
        Parse XML string to dictionary
        
        Args:
            xml_string: XML string to parse
            
        Returns:
            Dictionary representation of XML
        """
        try:
            root = ET.fromstring(xml_string)
            data = XMLParser._xml_to_dict(root)
            return {root.tag: data} if data else {root.tag: {}}
        except ET.ParseError as e:
            raise ValueError(f"Failed to parse XML: {str(e)}")
    
    @staticmethod
    def parse_device_info(xml_string: str) -> DeviceInfo:
        """
        Parse device information XML response
        
        Args:
            xml_string: XML response from /ISAPI/System/deviceinfo API
            
        Returns:
            DeviceInfo object
        """
        try:
            root = ET.fromstring(xml_string)
            
            # Extract device information
            device_info = DeviceInfo(
                device_name=XMLParser._get_text(root, 'deviceName'),
                device_id=XMLParser._get_text(root, 'deviceID'),
                model=XMLParser._get_text(root, 'model'),
                serial_number=XMLParser._get_text(root, 'serialNumber'),
                firmware_version=XMLParser._get_text(root, 'firmwareVersion'),
                hardware_version=XMLParser._get_text(root, 'hardwareVersion'),
                manufacturer=XMLParser._get_text(root, 'manufacturer'),
                mac_address=XMLParser._get_text(root, 'macAddress'),
                ipv4_address=XMLParser._get_text(root, 'ipv4Address'),
                ipv6_address=XMLParser._get_text(root, 'ipv6Address'),
                channels=int(XMLParser._get_text(root, 'channelNumber', '0') or '0')
            )
            return device_info
        except ET.ParseError as e:
            raise ValueError(f"Failed to parse device info XML: {str(e)}")
    
    @staticmethod
    def parse_channels(xml_string: str) -> List[Channel]:
        """
        Parse channels XML response
        
        Args:
            xml_string: XML response from /ISAPI/ContentMgmt/InputProxy/channels API
            
        Returns:
            List of Channel objects
        """
        try:
            root = ET.fromstring(xml_string)
            channels = []
            
            # Find all InputProxyChannel elements
            for channel_elem in root.findall('.//InputProxyChannel'):
                channel_id = XMLParser._get_text(channel_elem, 'id')
                
                channel = Channel(
                    channel_id=channel_id,
                    channel_name=XMLParser._get_text(channel_elem, 'name'),
                    enabled=XMLParser._get_text(channel_elem, 'enabled', 'true').lower() == 'true',
                    stream_type=XMLParser._get_text(channel_elem, 'streamType'),
                )
                
                # Try to get resolution from properties
                properties = channel_elem.find('properties')
                if properties is not None:
                    resolution = XMLParser._get_text(properties, 'resolution')
                    if resolution:
                        channel.resolution = resolution
                
                channels.append(channel)
            
            return channels
        except ET.ParseError as e:
            raise ValueError(f"Failed to parse channels XML: {str(e)}")
    
    @staticmethod
    def _get_text(element: ET.Element, tag: str, default: str = None) -> Optional[str]:
        """
        Get text content from child element
        
        Args:
            element: Parent element
            tag: Child tag name
            default: Default value if not found
            
        Returns:
            Text content or default value
        """
        child = element.find(tag)
        if child is not None and child.text:
            return child.text.strip()
        return default
