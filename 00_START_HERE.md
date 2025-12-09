# 🚀 START HERE - Hikvision ISAPI SDK

Welcome! This guide will get you up and running in 5 minutes.

## What Is This?

A Python SDK for **Hikvision NVR/DVR devices** that:
- ✅ Calls ISAPI endpoints directly (like curl)
- ✅ Automatically converts XML responses to Python objects
- ✅ Requires **no explicit connection management**
- ✅ Handles errors gracefully

## 30-Second Overview

```python
from hikvision_sdk import HikvisionClient

# Create client
client = HikvisionClient(host="192.168.1.100")

# Call methods directly - NO connect() needed!
response = client.get_device_info()
if response.success:
    device = response.data
    print(f"Device: {device.device_name}")
    print(f"Model: {device.model}")
```

That's it! 🎉

## 5-Minute Quick Start

### Step 1: Install Dependencies
```bash
pip install requests
```

### Step 2: Update quick_start.py
```bash
# Edit examples/quick_start.py
# Change this line:
host="192.168.1.100",  # ← Put your device IP here
```

### Step 3: Run It
```bash
python examples/quick_start.py
```

### Expected Output
```
Device: NVR-Test
Model: DS-7616NI-K2
...
✓ Channel 1: Front Door
✓ Channel 2: Back Door
✗ Channel 3: (disabled)
...
```

## 5 Available Methods

Each method directly calls an ISAPI endpoint:

### 1️⃣ Get Device Information
```python
response = client.get_device_info()
# Returns: DeviceInfo(device_name, model, channels, serial, firmware, ...)
```

### 2️⃣ Get All Channels
```python
response = client.get_channels()
# Returns: [Channel(id, name, enabled, resolution, ...), ...]
```

### 3️⃣ Get System Time
```python
response = client.get_system_time()
# Returns: dict with time info
```

### 4️⃣ Get Users
```python
response = client.get_users()
# Returns: dict with user info
```

### 5️⃣ Get Video Sources
```python
response = client.get_video_sources()
# Returns: dict with video source info
```

## Common Usage Patterns

### Pattern A: Simple Query
```python
client = HikvisionClient(host="192.168.1.100")
device = client.get_device_info().data
print(f"Device: {device.device_name}")
```

### Pattern B: Check Success
```python
response = client.get_device_info()
if response.success:
    device = response.data
    print(device.device_name)
else:
    print(f"Error: {response.error_message}")
```

### Pattern C: Context Manager (Recommended)
```python
with HikvisionClient(host="192.168.1.100") as client:
    device = client.get_device_info().data
    channels = client.get_channels().data
    # Auto cleanup
```

### Pattern D: Multiple Devices
```python
for host in ["192.168.1.100", "192.168.1.101"]:
    client = HikvisionClient(host=host)
    r = client.get_device_info()
    if r.success:
        print(f"{host}: {r.data.device_name}")
```

## Understanding Responses

All methods return `APIResponse`:

```python
response = client.get_device_info()

# Always check success
if response.success:
    # response.data has the parsed object
    device = response.data
    print(device.device_name)
else:
    # Detailed error info
    print(f"Error: {response.error_message}")
    print(f"Status: {response.status_code}")
```

## What Each Method Returns

```python
# Typed Objects
device = client.get_device_info().data      # DeviceInfo object
channels = client.get_channels().data       # [Channel] object list

# Dictionaries (generic XML parsing)
time = client.get_system_time().data        # dict
users = client.get_users().data             # dict
sources = client.get_video_sources().data   # dict
```

## Working with Objects

### DeviceInfo Object
```python
device = client.get_device_info().data
print(device.device_name)          # String
print(device.model)                # String
print(device.channels)             # Integer
print(device.serial_number)        # String
print(device.firmware_version)     # String
print(device.ipv4_address)         # String
print(device.to_dict())            # Convert to dict
```

### Channel Object
```python
for channel in client.get_channels().data:
    print(channel.channel_id)      # String
    print(channel.channel_name)    # String
    print(channel.enabled)         # Boolean
    print(channel.resolution)      # String
    print(channel.to_dict())       # Convert to dict
```

## Real-World Example

```python
from hikvision_sdk import HikvisionClient
import json

# Connect to device
client = HikvisionClient(
    host="192.168.1.100",
    username="admin",
    password="12345"
)

# Get device info
device_response = client.get_device_info()
if device_response.success:
    device = device_response.data
    print(f"🎥 Device: {device.device_name}")
    print(f"📦 Model: {device.model}")
    print(f"🔢 Channels: {device.channels}")
    print(f"🌐 IP: {device.ipv4_address}")
else:
    print(f"❌ Error: {device_response.error_message}")
    exit(1)

# Get channels
channels_response = client.get_channels()
if channels_response.success:
    print(f"\n📋 Channels ({len(channels_response.data)}):")
    for ch in channels_response.data:
        status = "🟢 ON" if ch.enabled else "🔴 OFF"
        print(f"  {status} Ch{ch.channel_id}: {ch.channel_name}")
else:
    print(f"❌ Error: {channels_response.error_message}")

# Export to JSON
data_export = {
    'device': device.to_dict(),
    'channels': [ch.to_dict() for ch in channels_response.data]
}
print(f"\n💾 JSON Export:\n{json.dumps(data_export, indent=2)}")
```

## Documentation Map

| Document | Purpose | Read First? |
|----------|---------|---|
| **00_START_HERE.md** | This file - quick intro | ✅ YES |
| **GETTING_STARTED.md** | Setup checklist | ✅ After this |
| **SDK_README.md** | Complete API reference | 📚 Reference |
| **ARCHITECTURE.md** | How it works | 📚 Advanced |
| **CURL_REFERENCE.md** | Curl equivalents | 📚 Reference |
| **PROJECT_OVERVIEW.md** | Project structure | 📚 Overview |

## Examples to Run

```bash
# Quick start (update IP first)
python examples/quick_start.py

# Comprehensive patterns
python examples/usage_example.py

# Multi-device monitoring
python examples/advanced_example.py
```

## Troubleshooting

### "Connection refused"
```bash
# 1. Check IP address
ping 192.168.1.100

# 2. Test with curl
curl --digest --user admin:12345 http://192.168.1.100:80/ISAPI/System/deviceinfo

# 3. Verify device is on network
# 4. Check firewall
```

### "Authentication failed"
```python
# Try different credentials
client = HikvisionClient(
    host="192.168.1.100",
    username="admin",     # Try different username
    password="12345"      # Try different password
)
```

### "Timeout"
```python
# Increase timeout
client = HikvisionClient(
    host="192.168.1.100",
    timeout=60  # Increase to 60 seconds
)
```

## Key Points to Remember

1. ✅ **No connect() required** - Call methods directly
2. ✅ **Check response.success** - Always verify before using data
3. ✅ **Use context manager** - For automatic cleanup
4. ✅ **Objects have .to_dict()** - For JSON conversion
5. ✅ **Use response.raw_response** - For debugging XML

## Next Steps

1. Run `python examples/quick_start.py` with your device IP
2. Read **GETTING_STARTED.md** for detailed checklist
3. Review **SDK_README.md** for full API documentation
4. Check examples for your use case
5. Integrate into your project

## Quick Reference

```python
# Import
from hikvision_sdk import HikvisionClient

# Create client
client = HikvisionClient(host="192.168.1.100")

# Use methods
device = client.get_device_info().data
channels = client.get_channels().data
time_info = client.get_system_time().data
users = client.get_users().data
sources = client.get_video_sources().data

# Context manager
with HikvisionClient(host="192.168.1.100") as client:
    device = client.get_device_info().data
```

## Still Have Questions?

1. Check **GETTING_STARTED.md** for setup help
2. Check **SDK_README.md** for API details
3. Check **CURL_REFERENCE.md** to understand endpoints
4. Review **examples/** for working code
5. Read **ARCHITECTURE.md** for design details

---

## You're Ready! 🚀

Take the 5-minute quick start and start using the SDK:

```bash
# 1. Install
pip install requests

# 2. Update IP in quick_start.py
nano examples/quick_start.py

# 3. Run
python examples/quick_start.py
```

Enjoy! 🎉
