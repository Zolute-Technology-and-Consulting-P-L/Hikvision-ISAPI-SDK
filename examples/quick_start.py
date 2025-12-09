#!/usr/bin/env python3
"""
Quick start example - Simplest way to use the Hikvision SDK

Each method directly calls an ISAPI endpoint and converts XML to Python objects.
No explicit connect() call needed - just call the methods!
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from hikvision_sdk import HikvisionClient

# Create a client
client = HikvisionClient(
    host="192.168.1.100",      # Your device IP
    username="admin",
    password="12345"
)

# METHOD 1: Get device information
# Equivalent to: curl --location 'http://192.168.1.100:80/ISAPI/System/deviceinfo'
print("Getting device information...")
device_response = client.get_device_info()

if device_response.success:
    device = device_response.data
    print(f"✓ Device: {device.device_name}")
    print(f"  Model: {device.model}")
    print(f"  Serial: {device.serial_number}")
    print(f"  Channels: {device.channels}")
    print(f"  Firmware: {device.firmware_version}")
else:
    print(f"✗ Error: {device_response.error_message}")


# METHOD 2: Get all channels
# Equivalent to: curl --location 'http://192.168.1.100:80/ISAPI/ContentMgmt/InputProxy/channels'
print("\nGetting channels...")
channels_response = client.get_channels()

if channels_response.success:
    for channel in channels_response.data:
        status = "✓ ON" if channel.enabled else "✗ OFF"
        print(f"{status} Channel {channel.channel_id}: {channel.channel_name}")
else:
    print(f"✗ Error: {channels_response.error_message}")


# METHOD 3: Get system time
# Equivalent to: curl --location 'http://192.168.1.100:80/ISAPI/System/time'
print("\nGetting system time...")
time_response = client.get_system_time()

if time_response.success:
    print(f"✓ System time: {time_response.data}")
else:
    print(f"✗ Error: {time_response.error_message}")


# METHOD 4: Get users
# Equivalent to: curl --location 'http://192.168.1.100:80/ISAPI/Security/users'
print("\nGetting users...")
users_response = client.get_users()

if users_response.success:
    print(f"✓ Users: {users_response.data}")
else:
    print(f"✗ Error: {users_response.error_message}")


# METHOD 5: Get video sources
# Equivalent to: curl --location 'http://192.168.1.100:80/ISAPI/ContentMgmt/InputProxy/videoSources'
print("\nGetting video sources...")
sources_response = client.get_video_sources()

if sources_response.success:
    print(f"✓ Video sources: {sources_response.data}")
else:
    print(f"✗ Error: {sources_response.error_message}")


# Clean up (optional)
client.disconnect()
