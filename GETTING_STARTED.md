# Getting Started Checklist

## Installation & Setup

- [ ] Clone/download the repository
- [ ] Verify Python 3.7+ is installed: `python --version`
- [ ] Install dependencies: `pip install requests`
- [ ] Verify installation: `python -c "import requests; print('OK')"`

## First Time Usage

- [ ] Read **SDK_README.md** - Full API documentation
- [ ] Read **ARCHITECTURE.md** - How the SDK works
- [ ] Review **IMPLEMENTATION_SUMMARY.md** - What was built
- [ ] Check **CURL_REFERENCE.md** - Endpoint equivalents

## Before Running Examples

- [ ] Have Hikvision device IP address
- [ ] Know username (usually "admin")
- [ ] Know password (default "12345")
- [ ] Verify device is on the network: `ping <device_ip>`
- [ ] Optional: Test with curl first:
  ```bash
  curl --digest --user admin:12345 http://<device_ip>:80/ISAPI/System/deviceinfo
  ```

## Running Examples

### Quick Start (5 minutes)
```bash
cd examples
# Edit quick_start.py - update IP and credentials
python quick_start.py
```

- [ ] Edit `quick_start.py` and update device IP
- [ ] Run: `python quick_start.py`
- [ ] Verify output shows device information
- [ ] Verify channels are listed

### Comprehensive Examples
```bash
# Edit usage_example.py - update IP and credentials
python usage_example.py
```

- [ ] Edit `usage_example.py` and uncomment examples
- [ ] Run: `python usage_example.py`
- [ ] Review different usage patterns
- [ ] Understand error handling

### Advanced Examples
```bash
# Edit advanced_example.py - update device configs
python advanced_example.py
```

- [ ] Edit `advanced_example.py` with your devices
- [ ] Run: `python advanced_example.py`
- [ ] See multi-device monitoring in action

## Basic Usage Template

Create `my_script.py`:

```python
from hikvision_sdk import HikvisionClient

# Create client
client = HikvisionClient(
    host="192.168.1.100",      # ← UPDATE THIS
    username="admin",           # ← UPDATE IF NEEDED
    password="12345"            # ← UPDATE IF NEEDED
)

# Get device info
response = client.get_device_info()
if response.success:
    device = response.data
    print(f"Device: {device.device_name}")
    print(f"Model: {device.model}")
    print(f"Channels: {device.channels}")
else:
    print(f"Error: {response.error_message}")

# Get channels
response = client.get_channels()
if response.success:
    for channel in response.data:
        print(f"Ch{channel.channel_id}: {channel.channel_name}")
else:
    print(f"Error: {response.error_message}")
```

Run: `python my_script.py`

- [ ] Copy template above
- [ ] Update device IP and credentials
- [ ] Run and verify output
- [ ] Modify for your use case

## Available Methods

After instantiation, these methods are available:

- [ ] **`get_device_info()`** - Returns DeviceInfo object
- [ ] **`get_channels()`** - Returns list of Channel objects
- [ ] **`get_system_time()`** - Returns time information
- [ ] **`get_users()`** - Returns user list
- [ ] **`get_video_sources()`** - Returns video sources

See CURL_REFERENCE.md for what each endpoint returns.

## Testing Connection

Quick test before using in production:

```bash
python -c "
from hikvision_sdk import HikvisionClient
client = HikvisionClient(host='192.168.1.100')
r = client.get_device_info()
print('Connected!' if r.success else f'Error: {r.error_message}')
"
```

- [ ] Test basic connectivity works
- [ ] Check device is reachable
- [ ] Verify credentials are correct

## Common Issues & Solutions

### Issue: "Connection refused"
- [ ] Verify device IP address
- [ ] Check if device is powered on
- [ ] Verify device is on same network
- [ ] Check firewall rules
- [ ] Test with curl first

### Issue: "Authentication failed"
- [ ] Verify username is correct
- [ ] Verify password is correct
- [ ] Check device web interface credentials
- [ ] Try default: admin / 12345

### Issue: "Timeout"
- [ ] Check network connection
- [ ] Verify device is responsive
- [ ] Increase timeout: `HikvisionClient(..., timeout=60)`

### Issue: "SSL certificate error"
- [ ] If using HTTPS, add: `verify_ssl=False`
- [ ] Or install proper certificates

### Issue: "ModuleNotFoundError: requests"
- [ ] Install requests: `pip install requests`

## Understanding Responses

All methods return `APIResponse`:

```python
response = client.get_device_info()

# Always check success first
if response.success:
    # Accessed parsed data
    device = response.data
    print(device.device_name)
else:
    # Handle error
    print(f"Status: {response.status_code}")
    print(f"Error: {response.error_message}")
    print(f"Raw: {response.raw_response}")
```

- [ ] Understand APIResponse structure
- [ ] Always check response.success
- [ ] Use response.data for parsed objects
- [ ] Use response.error_message for debugging

## Working with Objects

Once you have objects, use them:

```python
# DeviceInfo object
device = client.get_device_info().data
print(device.device_name)      # String
print(device.model)            # String
print(device.channels)         # Integer
print(device.to_dict())        # Dictionary
print(device)                  # String representation

# Channel object
for channel in client.get_channels().data:
    print(channel.channel_id)   # String
    print(channel.channel_name) # String
    print(channel.enabled)      # Boolean
    print(channel.to_dict())    # Dictionary
```

- [ ] Learn DeviceInfo attributes
- [ ] Learn Channel attributes
- [ ] Use .to_dict() for JSON conversion
- [ ] Convert to JSON: `json.dumps(device.to_dict())`

## Context Manager (Recommended)

Use `with` statement for automatic cleanup:

```python
with HikvisionClient(host="192.168.1.100") as client:
    device = client.get_device_info().data
    channels = client.get_channels().data
    # Automatically cleaned up here
```

- [ ] Use context manager in production code
- [ ] Ensures proper resource cleanup
- [ ] Simpler than manual disconnect()

## Next Steps

### For Simple Use
- [ ] Copy quick_start.py as template
- [ ] Customize for your needs
- [ ] Deploy to your project

### For Complex Use
- [ ] Review advanced_example.py
- [ ] Implement DeviceMonitor class
- [ ] Add error handling/logging
- [ ] Add data persistence

### For Contributing
- [ ] Read ARCHITECTURE.md
- [ ] Understand SDK structure
- [ ] Add new ISAPI endpoint methods
- [ ] Submit pull request

## Documentation Reference

| Document | Purpose |
|----------|---------|
| **SDK_README.md** | API reference, models, response handling |
| **ARCHITECTURE.md** | Design patterns, structure, extending |
| **CURL_REFERENCE.md** | Curl commands for each endpoint |
| **IMPLEMENTATION_SUMMARY.md** | Overview of what was built |
| **examples/quick_start.py** | 5-minute introduction |
| **examples/usage_example.py** | Comprehensive examples |
| **examples/advanced_example.py** | Multi-device monitoring |

- [ ] Bookmark these docs for reference
- [ ] Refer to them when stuck
- [ ] Share with team members

## Quick Reference

```python
from hikvision_sdk import HikvisionClient, DeviceInfo, Channel

# Create client (no connect needed!)
client = HikvisionClient(host="192.168.1.100")

# Call any method directly
device = client.get_device_info().data      # Returns DeviceInfo
channels = client.get_channels().data       # Returns [Channel]
time_info = client.get_system_time().data   # Returns dict
users = client.get_users().data             # Returns dict
sources = client.get_video_sources().data   # Returns dict

# Cleanup (optional - context manager is better)
client.disconnect()
```

- [ ] Save this quick reference
- [ ] Use as template for your code

## Success Criteria

When you're done, verify:

- [ ] Can create HikvisionClient with device IP
- [ ] Can call get_device_info() successfully
- [ ] Can call get_channels() successfully
- [ ] Device information prints correctly
- [ ] Channels print with proper details
- [ ] Understand response.success check
- [ ] Understand error handling
- [ ] Can modify and run examples
- [ ] Ready to integrate into your project

## Support

- Review all documentation first
- Check examples for your use case
- Enable logging for debugging:
  ```python
  import logging
  logging.basicConfig(level=logging.DEBUG)
  ```
- Check CURL_REFERENCE.md for endpoint details
- If still stuck, review ARCHITECTURE.md

---

**You're all set!** Start with quick_start.py and refer to docs as needed. 🚀
