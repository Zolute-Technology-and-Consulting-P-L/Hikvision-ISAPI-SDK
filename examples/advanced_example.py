"""
Advanced example: Real-world NVR/DVR monitoring scenario
"""

import sys
import json
import time
from pathlib import Path
from typing import List

sys.path.insert(0, str(Path(__file__).parent.parent))

from hikvision_sdk import HikvisionClient, DeviceInfo, Channel


class DeviceMonitor:
    """Monitor and manage multiple Hikvision devices"""
    
    def __init__(self):
        self.devices = {}
        self.channels_cache = {}
    
    def add_device(self, name: str, host: str, username: str, password: str) -> bool:
        """
        Add a device to monitor
        
        Args:
            name: Device name for reference
            host: Device IP address
            username: Authentication username
            password: Authentication password
            
        Returns:
            True if device added successfully
        """
        try:
            client = HikvisionClient(
                host=host,
                username=username,
                password=password
            )
            
            # Try to connect
            response = client.connect()
            if response.success:
                self.devices[name] = {
                    'client': client,
                    'host': host,
                    'info': None,
                    'channels': []
                }
                print(f"✓ Added device: {name}")
                return True
            else:
                print(f"✗ Failed to connect to {name}: {response.error_message}")
                return False
        except Exception as e:
            print(f"✗ Error adding device {name}: {e}")
            return False
    
    def refresh_device_info(self, device_name: str) -> bool:
        """
        Refresh device information
        
        Args:
            device_name: Name of device to refresh
            
        Returns:
            True if refresh successful
        """
        if device_name not in self.devices:
            return False
        
        device_data = self.devices[device_name]
        client = device_data['client']
        
        # Get device info
        info_response = client.get_device_info()
        if not info_response.success:
            print(f"✗ Failed to get info for {device_name}")
            return False
        
        device_data['info'] = info_response.data
        
        # Get channels
        channels_response = client.get_channels()
        if not channels_response.success:
            print(f"✗ Failed to get channels for {device_name}")
            return False
        
        device_data['channels'] = channels_response.data
        
        print(f"✓ Refreshed {device_name}")
        return True
    
    def print_summary(self):
        """Print summary of all devices"""
        print("\n" + "="*70)
        print("  DEVICE SUMMARY")
        print("="*70 + "\n")
        
        for device_name, device_data in self.devices.items():
            info: DeviceInfo = device_data['info']
            channels: List[Channel] = device_data['channels']
            
            if info is None:
                print(f"✗ {device_name}: No data available")
                continue
            
            print(f"Device: {device_name}")
            print(f"  Host: {device_data['host']}")
            print(f"  Model: {info.model}")
            print(f"  Serial: {info.serial_number}")
            print(f"  Firmware: {info.firmware_version}")
            print(f"  Channels: {len(channels)}/{info.channels}")
            print(f"  IP Address: {info.ipv4_address}")
            
            if channels:
                print(f"  Enabled Channels: {sum(1 for c in channels if c.enabled)}")
                for ch in channels:
                    status = "✓" if ch.enabled else "✗"
                    print(f"    {status} Ch{ch.channel_id}: {ch.channel_name}")
            
            print()
    
    def export_to_json(self, filename: str) -> bool:
        """
        Export device configuration to JSON
        
        Args:
            filename: Output filename
            
        Returns:
            True if export successful
        """
        try:
            export_data = {}
            
            for device_name, device_data in self.devices.items():
                info = device_data['info']
                channels = device_data['channels']
                
                if info is None:
                    continue
                
                export_data[device_name] = {
                    'device_info': info.to_dict(),
                    'channels': [ch.to_dict() for ch in channels]
                }
            
            with open(filename, 'w') as f:
                json.dump(export_data, f, indent=2)
            
            print(f"✓ Exported to {filename}")
            return True
        except Exception as e:
            print(f"✗ Export failed: {e}")
            return False
    
    def cleanup(self):
        """Disconnect all devices"""
        for device_name, device_data in self.devices.items():
            client = device_data['client']
            client.disconnect()
        print("✓ All devices disconnected")


def main():
    """Example: Monitor multiple devices"""
    
    print("\n" + "="*70)
    print("  HIKVISION DEVICE MONITOR - ADVANCED EXAMPLE")
    print("="*70 + "\n")
    
    # Create monitor
    monitor = DeviceMonitor()
    
    # Add devices (replace with real devices)
    print("Adding devices...")
    devices_to_add = [
        {
            'name': 'NVR-Main',
            'host': '192.168.1.100',
            'username': 'admin',
            'password': '12345'
        },
        {
            'name': 'DVR-Backup',
            'host': '192.168.1.101',
            'username': 'admin',
            'password': '12345'
        },
        {
            'name': 'NVR-Secondary',
            'host': '192.168.1.102',
            'username': 'admin',
            'password': '12345'
        },
    ]
    
    successful = 0
    for device_config in devices_to_add:
        if monitor.add_device(**device_config):
            successful += 1
    
    print(f"\nSuccessfully added {successful}/{len(devices_to_add)} devices\n")
    
    # Refresh information
    print("Refreshing device information...")
    for device_name in monitor.devices.keys():
        monitor.refresh_device_info(device_name)
    
    # Print summary
    monitor.print_summary()
    
    # Export to JSON
    print("Exporting configuration...")
    monitor.export_to_json('device_config.json')
    
    # Cleanup
    print("\nCleaning up...")
    monitor.cleanup()


if __name__ == "__main__":
    main()
