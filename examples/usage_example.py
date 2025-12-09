#!/usr/bin/env python3
"""
Example usage of Hikvision ISAPI SDK with independent endpoint methods

This script demonstrates how to use the SDK to:
1. Call individual ISAPI endpoints
2. Each method directly converts XML to Python objects
3. Examples of get_device_info(), get_channels(), get_system_time(), etc.
"""

import sys
import json
from pathlib import Path

# Add parent directory to path to import the SDK
sys.path.insert(0, str(Path(__file__).parent.parent))

from hikvision_sdk import HikvisionClient, DeviceInfo, Channel


def print_header(title: str):
    """Print a formatted header"""
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}\n")


def example_independent_endpoints():
    """Example showing independent ISAPI endpoint methods"""
    print_header("INDEPENDENT ENDPOINT METHODS")
    
    # Create client - no need to call connect()
    client = HikvisionClient(
        host="192.168.1.100",
        port=80,
        username="admin",
        password="12345",
        timeout=10
    )
    
    # METHOD 1: Get device info - directly calls GET /ISAPI/System/deviceinfo
    print("1. Calling get_device_info() -> GET /ISAPI/System/deviceinfo")
    print("-" * 70)
    device_response = client.get_device_info()
    
    if device_response.success:
        device_info: DeviceInfo = device_response.data
        print("✓ Device info retrieved and converted to DeviceInfo object:")
        print(f"  Device Name: {device_info.device_name}")
        print(f"  Model: {device_info.model}")
        print(f"  Serial Number: {device_info.serial_number}")
        print(f"  Firmware: {device_info.firmware_version}")
        print(f"  Total Channels: {device_info.channels}")
        print(f"  IP Address: {device_info.ipv4_address}")
        print(f"  MAC Address: {device_info.mac_address}")
    else:
        print(f"✗ Failed: {device_response.error_message}")
        print(f"  Status Code: {device_response.status_code}")
    
    # METHOD 2: Get channels - directly calls GET /ISAPI/ContentMgmt/InputProxy/channels
    print("\n2. Calling get_channels() -> GET /ISAPI/ContentMgmt/InputProxy/channels")
    print("-" * 70)
    channels_response = client.get_channels()
    
    if channels_response.success:
        channels: list[Channel] = channels_response.data
        print(f"✓ Retrieved {len(channels)} channel(s) as Channel objects:")
        
        for channel in channels:
            status = "✓ Enabled" if channel.enabled else "✗ Disabled"
            print(f"\n  Channel {channel.channel_id}: {channel.channel_name}")
            print(f"    Status: {status}")
            print(f"    Stream Type: {channel.stream_type}")
            if channel.resolution:
                print(f"    Resolution: {channel.resolution}")
    else:
        print(f"✗ Failed: {channels_response.error_message}")
    
    # METHOD 3: Get system time - directly calls GET /ISAPI/System/time
    print("\n3. Calling get_system_time() -> GET /ISAPI/System/time")
    print("-" * 70)
    time_response = client.get_system_time()
    
    if time_response.success:
        time_data = time_response.data
        print("✓ System time retrieved as dictionary:")
        print(f"  {json.dumps(time_data, indent=2)}")
    else:
        print(f"✗ Failed: {time_response.error_message}")
    
    # METHOD 4: Get users - directly calls GET /ISAPI/Security/users
    print("\n4. Calling get_users() -> GET /ISAPI/Security/users")
    print("-" * 70)
    users_response = client.get_users()
    
    if users_response.success:
        users_data = users_response.data
        print("✓ Users retrieved as dictionary:")
        print(f"  {json.dumps(users_data, indent=2)}")
    else:
        print(f"✗ Failed: {users_response.error_message}")
    
    # METHOD 5: Get video sources - directly calls GET /ISAPI/ContentMgmt/InputProxy/videoSources
    print("\n5. Calling get_video_sources() -> GET /ISAPI/ContentMgmt/InputProxy/videoSources")
    print("-" * 70)
    sources_response = client.get_video_sources()
    
    if sources_response.success:
        sources_data = sources_response.data
        print("✓ Video sources retrieved as dictionary:")
        print(f"  {json.dumps(sources_data, indent=2)}")
    else:
        print(f"✗ Failed: {sources_response.error_message}")


def example_with_context_manager():
    """Example using context manager"""
    print_header("USING CONTEXT MANAGER")
    
    try:
        with HikvisionClient(
            host="192.168.1.100",
            username="admin",
            password="12345"
        ) as client:
            print("Client initialized via context manager\n")
            
            # Call endpoint methods
            device_response = client.get_device_info()
            if device_response.success:
                device: DeviceInfo = device_response.data
                print(f"Device: {device.device_name}")
                print(f"Model: {device.model}")
                print(f"Channels: {device.channels}")
            
        print("\n✓ Automatically cleaned up on exit")
    except Exception as e:
        print(f"✗ Error: {e}")


def example_error_handling():
    """Example with comprehensive error handling"""
    print_header("ERROR HANDLING")
    
    client = HikvisionClient(
        host="192.168.1.100",
        username="admin",
        password="wrongpassword"
    )
    
    # Try to get device info with wrong credentials
    response = client.get_device_info()
    
    print("Attempting to get device info with wrong credentials:\n")
    
    if response.success:
        print(f"✓ Status: {response.status_code}")
        print(f"✓ Device: {response.data.device_name}")
    else:
        print(f"✗ Success: {response.success}")
        print(f"✗ Status Code: {response.status_code}")
        print(f"✗ Error Message: {response.error_message}")
        
        # Raw XML response is available for debugging
        if response.raw_response:
            print(f"✗ Raw Response: {response.raw_response[:100]}...")


def example_data_as_objects():
    """Example showing object-oriented response data"""
    print_header("RESPONSE DATA AS OBJECTS")
    
    client = HikvisionClient(host="192.168.1.100")
    
    device_response = client.get_device_info()
    if device_response.success:
        device: DeviceInfo = device_response.data
        
        print("DeviceInfo object with methods and attributes:")
        print(f"  Object: {device}")
        print(f"  String representation: {str(device)}")
        print(f"  As dictionary: {device.to_dict()}")
        print(f"  As JSON: {json.dumps(device.to_dict(), indent=2)}")
    
    channels_response = client.get_channels()
    if channels_response.success:
        channels: list[Channel] = channels_response.data
        
        print(f"\nChannel objects (list of {len(channels)}):")
        for channel in channels:
            print(f"  {channel}")
            print(f"    As dict: {channel.to_dict()}")


def example_multiple_devices():
    """Example managing multiple devices"""
    print_header("MULTIPLE DEVICES")
    
    devices_config = [
        {"name": "NVR-Main", "host": "192.168.1.100"},
        {"name": "DVR-Backup", "host": "192.168.1.101"},
        {"name": "NVR-Secondary", "host": "192.168.1.102"},
    ]
    
    results = {}
    
    # Query all devices in parallel-like manner
    for config in devices_config:
        device_name = config["name"]
        host = config["host"]
        
        client = HikvisionClient(host=host)
        response = client.get_device_info()
        
        if response.success:
            device: DeviceInfo = response.data
            results[device_name] = {
                'status': 'success',
                'device_info': device.to_dict()
            }
            print(f"✓ {device_name}: {device.device_name} ({device.model})")
        else:
            results[device_name] = {
                'status': 'error',
                'error': response.error_message
            }
            print(f"✗ {device_name}: {response.error_message}")
    
    print(f"\nResults summary:")
    print(json.dumps(results, indent=2))


def main():
    """Run examples"""
    print("\n" + "="*70)
    print("  HIKVISION ISAPI SDK - INDEPENDENT ENDPOINT METHODS")
    print("="*70)
    
    print("\nEach method directly calls an ISAPI endpoint and converts XML to objects:")
    print("  - get_device_info() -> /ISAPI/System/deviceinfo -> DeviceInfo object")
    print("  - get_channels() -> /ISAPI/ContentMgmt/InputProxy/channels -> [Channel] objects")
    print("  - get_system_time() -> /ISAPI/System/time -> dict")
    print("  - get_users() -> /ISAPI/Security/users -> dict")
    print("  - get_video_sources() -> /ISAPI/ContentMgmt/InputProxy/videoSources -> dict")
    
    print("\n✓ No connect() required - methods work independently")
    print("✓ All XML responses automatically converted to Python objects")
    print("✓ Each method is self-contained and can be called directly")
    
    print("\nNote: Update IP addresses and credentials before running with real devices")
    print("Examples marked with network calls show the curl equivalents\n")
    
    # Run data conversion example (doesn't require network)
    example_data_as_objects()
    
    # Uncomment to run with real devices:
    # example_independent_endpoints()
    # example_with_context_manager()
    # example_error_handling()
    # example_multiple_devices()


if __name__ == "__main__":
    main()
