# Hikvision ISAPI - Curl Command Reference

This document shows the equivalent `curl` commands for each SDK method.

## Overview

Every SDK method directly calls an ISAPI endpoint. Here are the curl equivalents:

## Device Information

### SDK Method
```python
response = client.get_device_info()
device = response.data  # DeviceInfo object
```

### Equivalent Curl Command
```bash
curl --location 'http://192.168.1.100:80/ISAPI/System/deviceinfo' \
  --basic --user admin:12345
```

### Response Format
```xml
<?xml version="1.0"?>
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
    <ipv6Address></ipv6Address>
    <channelNumber>16</channelNumber>
</Device>
```

---

## Channels

### SDK Method
```python
response = client.get_channels()
channels = response.data  # List[Channel]
```

### Equivalent Curl Command
```bash
curl --location 'http://192.168.1.100:80/ISAPI/ContentMgmt/InputProxy/channels' \
  --basic --user admin:12345
```

### Response Format
```xml
<?xml version="1.0"?>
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
</InputProxyChannelList>
```

---

## System Time

### SDK Method
```python
response = client.get_system_time()
time_info = response.data  # dict
```

### Equivalent Curl Command
```bash
curl --location 'http://192.168.1.100:80/ISAPI/System/time' \
  --basic --user admin:12345
```

### Response Format
```xml
<?xml version="1.0"?>
<Time>
    <timeZone>CST-8:00:00</timeZone>
    <localTime>2024-12-09T15:30:45</localTime>
</Time>
```

---

## Users

### SDK Method
```python
response = client.get_users()
users = response.data  # dict
```

### Equivalent Curl Command
```bash
curl --location 'http://192.168.1.100:80/ISAPI/Security/users' \
  --basic --user admin:12345
```

### Response Format
```xml
<?xml version="1.0"?>
<UserList>
    <User>
        <id>1</id>
        <username>admin</username>
        <password>****</password>
        <userLevel>0</userLevel>
        <enabled>true</enabled>
    </User>
    <User>
        <id>2</id>
        <username>user1</username>
        <password>****</password>
        <userLevel>1</userLevel>
        <enabled>true</enabled>
    </User>
</UserList>
```

---

## Video Sources

### SDK Method
```python
response = client.get_video_sources()
sources = response.data  # dict
```

### Equivalent Curl Command
```bash
curl --location 'http://192.168.1.100:80/ISAPI/ContentMgmt/InputProxy/videoSources' \
  --basic --user admin:12345
```

### Response Format
```xml
<?xml version="1.0"?>
<VideoSourceList>
    <VideoSource>
        <id>1</id>
        <name>Channel 1</name>
        <enabled>true</enabled>
        <resolution>2560x1920</resolution>
    </VideoSource>
</VideoSourceList>
```

---

## Using With Digest Authentication

If the device uses HTTP Digest Authentication instead of Basic Auth:

```bash
# Basic Authentication (username:password in URL)
curl --location 'http://admin:12345@192.168.1.100:80/ISAPI/System/deviceinfo'

# Or with HTTP Basic flag
curl --location 'http://192.168.1.100:80/ISAPI/System/deviceinfo' \
  --basic --user admin:12345

# Digest Authentication (requires --digest flag)
curl --location 'http://192.168.1.100:80/ISAPI/System/deviceinfo' \
  --digest --user admin:12345
```

The SDK uses Digest Authentication by default (HTTPDigestAuth).

---

## Custom Requests

To make custom ISAPI requests using the SDK:

```python
# For endpoints not yet implemented in SDK
response = client._make_request('/ISAPI/Custom/Endpoint')

if response.success:
    # Parse XML response manually
    from hikvision_sdk.parser import XMLParser
    data = XMLParser.parse_xml(response.raw_response)
    print(data)
else:
    print(f"Error: {response.error_message}")
```

---

## Common Hikvision ISAPI Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/ISAPI/System/deviceinfo` | GET | Device information |
| `/ISAPI/System/time` | GET | System time |
| `/ISAPI/System/systemlog` | GET | System log |
| `/ISAPI/Security/users` | GET | User list |
| `/ISAPI/ContentMgmt/InputProxy/channels` | GET | Channel list |
| `/ISAPI/ContentMgmt/InputProxy/videoSources` | GET | Video sources |
| `/ISAPI/ContentMgmt/Recording/recordStatus` | GET | Recording status |
| `/ISAPI/ContentMgmt/Recording/searchRecord` | POST | Search records |
| `/ISAPI/EventMgmt/EventList` | GET | Event list |
| `/ISAPI/Streaming/channels/{id}/video` | GET | Video stream |

---

## Testing Endpoints with Curl

Quick test to verify device connectivity:

```bash
# Test basic connectivity
curl -v 'http://192.168.1.100:80/ISAPI/System/deviceinfo' \
  --digest --user admin:12345

# Check response code
curl -o /dev/null -s -w "%{http_code}" 'http://192.168.1.100:80/ISAPI/System/deviceinfo' \
  --digest --user admin:12345

# Save response to file
curl 'http://192.168.1.100:80/ISAPI/System/deviceinfo' \
  --digest --user admin:12345 \
  -o device_info.xml

# Pretty print XML response
curl 'http://192.168.1.100:80/ISAPI/System/deviceinfo' \
  --digest --user admin:12345 | xmllint --format -
```

---

## Python Equivalent

Instead of using curl, use the SDK:

```python
from hikvision_sdk import HikvisionClient
import json

client = HikvisionClient(
    host="192.168.1.100",
    username="admin",
    password="12345"
)

# Get device info
response = client.get_device_info()
if response.success:
    device = response.data
    print(f"Device: {device.device_name}")
    print(f"Model: {device.model}")
    print(json.dumps(device.to_dict(), indent=2))

# Get channels
response = client.get_channels()
if response.success:
    for channel in response.data:
        print(f"Channel {channel.channel_id}: {channel.channel_name}")
```

---

## Debugging

### View Raw XML Response
```python
response = client.get_device_info()
if not response.success:
    print(f"Raw XML: {response.raw_response}")
```

### Enable Logging
```python
import logging

logging.basicConfig(level=logging.DEBUG)
client = HikvisionClient(host="192.168.1.100")
response = client.get_device_info()  # Will print debug info
```

### Compare with Curl
```bash
# Save curl response
curl 'http://192.168.1.100:80/ISAPI/System/deviceinfo' \
  --digest --user admin:12345 > curl_response.xml

# View raw response from SDK
python -c "
from hikvision_sdk import HikvisionClient
client = HikvisionClient(host='192.168.1.100')
response = client.get_device_info()
print(response.raw_response)
" > sdk_response.xml

# Compare
diff curl_response.xml sdk_response.xml
```
