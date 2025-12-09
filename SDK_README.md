# Hikvision ISAPI Python SDK

A comprehensive Python SDK for interacting with Hikvision NVR/DVR devices via ISAPI (Interface Communication Protocol).

## Features

- **Independent ISAPI Methods**: Each method directly calls a specific ISAPI endpoint
  - No explicit `connect()` required - call methods directly
  - Each method: `endpoint` → `HTTP GET/POST` → `XML response` → `Python object`
- **Automatic XML-to-Object Conversion**: XML responses automatically converted to Python objects
- **Easy Device Querying**: Simple methods for device info, channels, time, users, video sources
- **HTTP Digest Authentication**: Built-in support for Hikvision authentication
- **Error Handling**: Comprehensive error responses with status codes and messages
- **Context Manager Support**: Automatic resource cleanup with `with` statements
- **Logging Support**: Built-in logging for debugging

## Installation

### Requirements
- Python 3.7+
- requests library

### Setup

```bash
pip install requests
```

## Quick Start

### Simplest Usage - No connect() needed!

```python
from hikvision_sdk import HikvisionClient

# Create client
client = HikvisionClient(
    host="192.168.1.100",
    username="admin",
    password="12345"
)

# METHOD 1: Call get_device_info() directly
# Equivalent to: curl --location 'http://192.168.1.100:80/ISAPI/System/deviceinfo'
response = client.get_device_info()
if response.success:
    device = response.data  # DeviceInfo object
    print(f"Device: {device.device_name}")
    print(f"Model: {device.model}")
    print(f"Channels: {device.channels}")

# METHOD 2: Call get_channels() directly
# Equivalent to: curl --location 'http://192.168.1.100:80/ISAPI/ContentMgmt/InputProxy/channels'
response = client.get_channels()
if response.success:
    for channel in response.data:
        print(f"Channel {channel.channel_id}: {channel.channel_name}")

# METHOD 3: Call get_system_time() directly
# Equivalent to: curl --location 'http://192.168.1.100:80/ISAPI/System/time'
response = client.get_system_time()
if response.success:
    print(f"Time: {response.data}")
```

## How It Works

Each SDK method is **independent** and directly calls the ISAPI endpoint:

```
Client Method          ISAPI Endpoint                    Response
─────────────────────────────────────────────────────────────────────────
get_device_info()  → /ISAPI/System/deviceinfo          → XML → DeviceInfo
get_channels()     → /ISAPI/ContentMgmt/InputProxy/channels → XML → [Channel]
get_system_time()  → /ISAPI/System/time                → XML → dict
get_users()        → /ISAPI/Security/users             → XML → dict
get_video_sources()→ /ISAPI/ContentMgmt/InputProxy/videoSources → XML → dict
```

No explicit `connect()` call required - each method works independently!

## API Reference

### HikvisionClient

Main client for interacting with Hikvision devices.

#### Constructor

```python
HikvisionClient(
    host: str,                    # Device IP or hostname
    port: int = 80,               # HTTP/HTTPS port
    username: str = "admin",      # Authentication username
    password: str = "12345",      # Authentication password
    timeout: int = 30,            # Request timeout in seconds
    verify_ssl: bool = False,     # Verify SSL certificate
    use_https: bool = False       # Use HTTPS instead of HTTP
)
```

#### Independent Methods

**`get_device_info() -> APIResponse`**

Calls `GET /ISAPI/System/deviceinfo`

Returns: `APIResponse` with `DeviceInfo` object in `data` field

```python
response = client.get_device_info()
if response.success:
    device: DeviceInfo = response.data
    print(device.device_name)
```

**`get_channels() -> APIResponse`**

Calls `GET /ISAPI/ContentMgmt/InputProxy/channels`

Returns: `APIResponse` with list of `Channel` objects in `data` field

```python
response = client.get_channels()
if response.success:
    channels: list[Channel] = response.data
    for ch in channels:
        print(f"Channel {ch.channel_id}: {ch.channel_name}")
```

**`get_system_time() -> APIResponse`**

Calls `GET /ISAPI/System/time`

Returns: `APIResponse` with time data as dictionary

```python
response = client.get_system_time()
if response.success:
    time_data = response.data
    print(time_data)
```

**`get_users() -> APIResponse`**

Calls `GET /ISAPI/Security/users`

Returns: `APIResponse` with users data as dictionary

```python
response = client.get_users()
if response.success:
    users = response.data
    print(users)
```

**`get_video_sources() -> APIResponse`**

Calls `GET /ISAPI/ContentMgmt/InputProxy/videoSources`

Returns: `APIResponse` with video sources data as dictionary

```python
response = client.get_video_sources()
if response.success:
    sources = response.data
    print(sources)
```

#### Connection Management

**`connect() -> APIResponse`**

Test connection by calling `get_device_info()`

```python
response = client.connect()
if response.success:
    print("Connected!")
```

**`disconnect() -> None`**

Close connection and cleanup resources

```python
client.disconnect()
```

**`is_connected() -> bool`**

Check if session exists

```python
if client.is_connected():
    print("Session active")
```

### Models

#### DeviceInfo

Device information object with attributes:

```python
device_name: str           # Device name
device_id: str             # Device ID
model: str                 # Device model
serial_number: str         # Serial number
firmware_version: str      # Firmware version
hardware_version: str      # Hardware version
manufacturer: str          # Manufacturer
mac_address: str           # MAC address
ipv4_address: str          # IPv4 address
ipv6_address: str          # IPv6 address
channels: int              # Number of channels
```

Methods:
- `to_dict() -> dict`: Convert to dictionary

#### Channel

Channel/camera information object:

```python
channel_id: str            # Channel ID
channel_name: str          # Channel name
resolution: str            # Video resolution
enabled: bool              # Is enabled
record_enabled: bool       # Is recording enabled
stream_type: str           # Stream type
additional_info: dict      # Additional properties
```

Methods:
- `to_dict() -> dict`: Convert to dictionary

#### APIResponse

Generic API response wrapper:

```python
success: bool              # Request success status
status_code: int           # HTTP status code
data: Any                  # Response data (parsed object)
error_message: str         # Error message if failed
raw_response: str          # Raw XML response
```

Methods:
- `to_dict() -> dict`: Convert to dictionary

## Response Handling

All methods return an `APIResponse` object:

```python
response = client.get_device_info()

if response.success:
    # Process the data
    device = response.data  # Python object (DeviceInfo, list, or dict)
    print(f"Device: {device.device_name}")
else:
    # Handle error
    print(f"Error: {response.error_message}")
    print(f"Status Code: {response.status_code}")
    if response.raw_response:
        print(f"Raw XML: {response.raw_response}")
```

## Examples

### Example 1: Basic Usage (No connect() needed)

```python
from hikvision_sdk import HikvisionClient

client = HikvisionClient(host="192.168.1.100")

# Call methods directly - no connect() needed!
device_response = client.get_device_info()
channels_response = client.get_channels()
time_response = client.get_system_time()

if device_response.success:
    print(f"Device: {device_response.data.device_name}")

if channels_response.success:
    print(f"Channels: {len(channels_response.data)}")

if time_response.success:
    print(f"Time: {time_response.data}")
```

### Example 2: Using Context Manager

```python
with HikvisionClient(host="192.168.1.100") as client:
    device_response = client.get_device_info()
    if device_response.success:
        device = device_response.data
        print(f"Device: {device.device_name}")
        print(f"Model: {device.model}")
```

### Example 3: Error Handling

```python
client = HikvisionClient(host="192.168.1.100", password="wrong")

response = client.get_device_info()
if not response.success:
    print(f"Failed with status {response.status_code}")
    print(f"Error: {response.error_message}")
    print(f"Raw response: {response.raw_response[:100]}")
```

### Example 4: Multiple Devices

```python
devices = ["192.168.1.100", "192.168.1.101", "192.168.1.102"]

for host in devices:
    client = HikvisionClient(host=host)
    response = client.get_device_info()
    
    if response.success:
        device = response.data
        print(f"{host}: {device.device_name} ({device.channels} channels)")
    else:
        print(f"{host}: Connection failed - {response.error_message}")
```

### Example 5: Data Conversion to JSON

```python
import json

client = HikvisionClient(host="192.168.1.100")
response = client.get_device_info()

if response.success:
    device = response.data
    
    # Convert to dictionary
    device_dict = device.to_dict()
    
    # Convert to JSON
    device_json = json.dumps(device_dict, indent=2)
    print(device_json)
```

## Run Examples

```bash
# Quick start
python examples/quick_start.py

# Comprehensive examples
python examples/usage_example.py

# Advanced multi-device monitoring
python examples/advanced_example.py
```

## Troubleshooting

### Connection Refused
- Verify device IP address and port
- Ensure Hikvision device is accessible on network
- Check firewall rules

### Authentication Failed
- Verify username and password
- Ensure HTTP Digest Authentication is enabled
- Check user permissions

### Timeout
- Increase timeout value in constructor: `timeout=60`
- Check network latency to device
- Verify device is responsive

### SSL Certificate Errors
- Set `verify_ssl=False` for testing (not for production)
- Install proper SSL certificates

### Parse Errors
- Raw XML response is available in `response.raw_response`
- Check ISAPI documentation for response format
- Enable logging for debugging

## Contributing

Contributions welcome! Please:
1. Create a feature branch
2. Make changes
3. Add tests if applicable
4. Submit a pull request

## License

See LICENSE file

## Support

For issues or questions, open an issue in the repository.

## Changelog

### Version 1.0.0
- Initial release
- Independent methods for each ISAPI endpoint
- Automatic XML-to-object conversion
- Support for device info, channels, time, users, video sources
- HTTP Digest Authentication
- Context manager support


## API Reference

### HikvisionClient

Main client for interacting with Hikvision devices.

#### Constructor

```python
HikvisionClient(
    host: str,                    # Device IP or hostname
    port: int = 80,               # HTTP port (default: 80)
    username: str = "admin",      # Authentication username
    password: str = "12345",      # Authentication password
    timeout: int = 30,            # Request timeout in seconds
    verify_ssl: bool = False      # Verify SSL certificate
)
```

#### Methods

**`connect() -> APIResponse`**

Establishes connection to the device and verifies credentials.

Returns:
- `APIResponse` with `success=True` if connection successful

**`disconnect() -> None`**

Closes the connection to the device.

**`is_connected() -> bool`**

Returns connection status.

**`get_device_info() -> APIResponse`**

Retrieves device information.

Returns:
- `APIResponse` with `data` containing `DeviceInfo` object

**`get_channels() -> APIResponse`**

Retrieves list of channels/cameras.

Returns:
- `APIResponse` with `data` containing list of `Channel` objects

### Models

#### DeviceInfo

Device information object with the following attributes:

```python
device_name: str           # Device name
device_id: str             # Device ID
model: str                 # Device model
serial_number: str         # Serial number
firmware_version: str      # Firmware version
hardware_version: str      # Hardware version
manufacturer: str          # Manufacturer name
mac_address: str           # MAC address
ipv4_address: str          # IPv4 address
ipv6_address: str          # IPv6 address
channels: int              # Number of channels
```

Methods:
- `to_dict() -> dict`: Convert to dictionary

#### Channel

Channel/camera information object:

```python
channel_id: str            # Channel ID
channel_name: str          # Channel name
resolution: str            # Video resolution
enabled: bool              # Is channel enabled
record_enabled: bool       # Is recording enabled
stream_type: str           # Stream type
additional_info: dict      # Additional properties
```

Methods:
- `to_dict() -> dict`: Convert to dictionary

#### APIResponse

Generic API response wrapper:

```python
success: bool              # Request success status
status_code: int           # HTTP status code
data: Any                  # Response data (parsed object)
error_message: str         # Error message if failed
raw_response: str          # Raw XML response
```

Methods:
- `to_dict() -> dict`: Convert to dictionary

## Response Handling

All API methods return an `APIResponse` object:

```python
response = client.get_device_info()

if response.success:
    device = response.data  # DeviceInfo object
    print(f"Device: {device.device_name}")
else:
    print(f"Error: {response.error_message}")
    print(f"Status Code: {response.status_code}")
```

## Error Handling

```python
from hikvision_sdk import HikvisionClient

client = HikvisionClient(host="192.168.1.100")

# Handle connection errors
response = client.connect()
if not response.success:
    print(f"Connection failed: {response.error_message}")

# Handle API errors
device_response = client.get_device_info()
if not device_response.success:
    print(f"API Error: {device_response.error_message}")
    print(f"HTTP Status: {device_response.status_code}")
```

## Examples

See `/examples/usage_example.py` for comprehensive examples including:
- Basic usage
- Context manager usage
- Error handling
- Data conversion
- Managing multiple devices

Run examples:

```bash
python examples/usage_example.py
```

## XML Response Parsing

The SDK automatically parses Hikvision ISAPI XML responses into Python objects using the `XMLParser` class:

```python
from hikvision_sdk.parser import XMLParser

# Parse custom XML
xml_string = """<Device>
    <deviceName>MyDevice</deviceName>
    <model>DS-7616NI-K2</model>
</Device>"""

data = XMLParser.parse_xml(xml_string)
# Returns: {'Device': {'deviceName': 'MyDevice', 'model': 'DS-7616NI-K2'}}
```

## Supported ISAPI Endpoints

- `/ISAPI/System/deviceinfo` - Get device information
- `/ISAPI/ContentMgmt/InputProxy/channels` - Get channels

## Troubleshooting

### Connection Refused
- Verify device IP address and port
- Ensure Hikvision device is accessible on the network
- Check firewall rules

### Authentication Failed
- Verify username and password
- Ensure HTTP Digest Authentication is enabled on the device
- Check user permissions

### Timeout
- Increase timeout value in constructor
- Check network latency to device
- Verify device is responsive

### SSL Certificate Errors
- Set `verify_ssl=False` for testing (not recommended for production)
- Install proper SSL certificates on device

## Contributing

Contributions are welcome! Please follow these guidelines:

1. Create a feature branch
2. Make your changes
3. Add tests if applicable
4. Submit a pull request

## License

See LICENSE file for details

## Support

For issues, questions, or suggestions, please open an issue in the repository.

## Changelog

### Version 1.0.0
- Initial release
- Support for device info retrieval
- Support for channel listing
- XML to object parsing
- HTTP Digest Authentication
