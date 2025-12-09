# Architecture Overview - Independent ISAPI Methods

## New Design

The Hikvision SDK has been refactored to use **independent methods** where each method directly calls a specific ISAPI endpoint and converts the XML response to Python objects.

### Before (Old Design)
```
Client → connect() → get_device_info() → _get() → /ISAPI/System/deviceinfo
              ↓
         Need to call connect() first
         Connection state tracking
```

### After (New Design)
```
Client.get_device_info() → _make_request() → /ISAPI/System/deviceinfo → XMLParser → DeviceInfo
Client.get_channels() → _make_request() → /ISAPI/ContentMgmt/InputProxy/channels → XMLParser → [Channel]
Client.get_system_time() → _make_request() → /ISAPI/System/time → XMLParser → dict
Client.get_users() → _make_request() → /ISAPI/Security/users → XMLParser → dict
Client.get_video_sources() → _make_request() → /ISAPI/ContentMgmt/InputProxy/videoSources → XMLParser → dict
```

## Key Features

### 1. Independent Methods
- Each method directly calls an ISAPI endpoint
- **No explicit `connect()` required**
- Methods are self-contained and work independently
- Similar to direct `curl` commands

### 2. Direct Endpoint Mapping
Every SDK method maps to a specific curl command:

```python
# SDK Method                    Equivalent curl command
client.get_device_info()       # curl --location 'http://host/ISAPI/System/deviceinfo'
client.get_channels()          # curl --location 'http://host/ISAPI/ContentMgmt/InputProxy/channels'
client.get_system_time()       # curl --location 'http://host/ISAPI/System/time'
client.get_users()             # curl --location 'http://host/ISAPI/Security/users'
client.get_video_sources()     # curl --location 'http://host/ISAPI/ContentMgmt/InputProxy/videoSources'
```

### 3. Automatic XML-to-Object Conversion
- XML response → XMLParser → Python object
- For known endpoints (device_info, channels), returns typed objects (DeviceInfo, Channel)
- For other endpoints, returns dictionaries
- Raw XML available in response.raw_response for debugging

### 4. Single Request Handler
```python
_make_request(endpoint, method="GET", data=None)
```
- Handles all HTTP operations
- Session management with digest authentication
- Automatic retry logic (can be added)
- Error handling with detailed responses

## Usage Patterns

### Pattern 1: Simple Query
```python
client = HikvisionClient(host="192.168.1.100")
response = client.get_device_info()
if response.success:
    device = response.data
    print(device.device_name)
```

### Pattern 2: Error Handling
```python
response = client.get_device_info()
if not response.success:
    print(f"Error: {response.error_message}")
    print(f"Status: {response.status_code}")
```

### Pattern 3: Multiple Queries
```python
client = HikvisionClient(host="192.168.1.100")
device = client.get_device_info().data
channels = client.get_channels().data
time_info = client.get_system_time().data
users = client.get_users().data
```

### Pattern 4: Context Manager
```python
with HikvisionClient(host="192.168.1.100") as client:
    device = client.get_device_info().data
    channels = client.get_channels().data
```

## Response Structure

All methods return `APIResponse`:

```python
class APIResponse:
    success: bool              # True/False
    status_code: int           # 200, 401, 404, etc.
    data: Any                  # DeviceInfo, [Channel], dict, or None
    error_message: str         # Error description
    raw_response: str          # Raw XML (for debugging)
```

## File Structure

```
hikvision_sdk/
├── __init__.py           # Package exports
├── client.py             # HikvisionClient with independent methods
├── models.py             # DeviceInfo, Channel, APIResponse
├── parser.py             # XMLParser for XML->Object conversion
└── exceptions.py         # Custom exceptions

examples/
├── quick_start.py        # Simple 5-minute start
├── usage_example.py      # Comprehensive examples
└── advanced_example.py   # Multi-device monitoring
```

## Supported Endpoints

### Currently Implemented
1. **get_device_info()** → `/ISAPI/System/deviceinfo` → DeviceInfo object
2. **get_channels()** → `/ISAPI/ContentMgmt/InputProxy/channels` → [Channel] objects
3. **get_system_time()** → `/ISAPI/System/time` → dict
4. **get_users()** → `/ISAPI/Security/users` → dict
5. **get_video_sources()** → `/ISAPI/ContentMgmt/InputProxy/videoSources` → dict

### Adding New Endpoints
To add a new ISAPI endpoint method:

```python
def get_new_endpoint(self) -> APIResponse:
    """
    Get data from new endpoint
    Equivalent to: curl --location 'http://host/ISAPI/Some/Path'
    """
    logger.info("Calling GET /ISAPI/Some/Path")
    
    # Make request
    response = self._make_request('/ISAPI/Some/Path')
    
    if not response.success:
        return response
    
    try:
        # Parse response (create parser method if needed)
        data = XMLParser.parse_something(response.raw_response)
        response.data = data
        return response
    except Exception as e:
        return APIResponse(
            success=False,
            status_code=response.status_code,
            error_message=f"Parse error: {str(e)}",
            raw_response=response.raw_response
        )
```

## Authentication

- Uses HTTP Digest Authentication
- Credentials passed to HikvisionClient constructor
- Session created on first request (lazy initialization)
- Can be reused for multiple requests

## Benefits

1. ✓ **Simplicity**: No connection state management
2. ✓ **Independence**: Each method is standalone
3. ✓ **Clarity**: Direct mapping to ISAPI endpoints
4. ✓ **Flexibility**: Can call any combination of methods
5. ✓ **Type Safety**: Known endpoints return typed objects
6. ✓ **Extensibility**: Easy to add new endpoints
7. ✓ **Debugging**: Raw XML response available
8. ✓ **Error Handling**: Detailed error information

## Migration from Old API

If you were using the old API:

```python
# OLD WAY
client = HikvisionClient(host="192.168.1.100")
client.connect()
device = client.get_device_info().data
channels = client.get_channels().data
client.disconnect()

# NEW WAY - No connect/disconnect needed!
client = HikvisionClient(host="192.168.1.100")
device = client.get_device_info().data
channels = client.get_channels().data
# Cleanup happens automatically
```

Or use context manager:

```python
# NEW WAY - With automatic cleanup
with HikvisionClient(host="192.168.1.100") as client:
    device = client.get_device_info().data
    channels = client.get_channels().data
```
