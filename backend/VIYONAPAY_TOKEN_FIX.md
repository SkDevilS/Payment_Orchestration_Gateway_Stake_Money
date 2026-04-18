# Viyonapay Token Management Fix

## Problem

Viyonapay team confirmed that their tokens have the following behavior:
- Tokens are valid for 30 minutes
- **CRITICAL**: When a new token is generated, ALL previous tokens become invalid immediately
- This means only ONE token can be active at any time

## Previous Issue

The application was creating multiple instances of `ViyonapayService`:
1. Singleton instance at the bottom of `viyonapay_service.py`
2. New instance in `viyonapay_routes.py`
3. New instances in `async_helpers.py` for each payin request

Each instance had its own token cache. When one instance generated a new token, it would invalidate the tokens held by other instances, causing API calls to fail with authentication errors.

## Solution

Implemented a proper **Singleton Pattern** with **Thread-Safe Token Management**:

### 1. Singleton Pattern
```python
class ViyonapayService:
    _instance = None
    _lock = threading.Lock()
    
    # Class-level token storage (shared across all instances)
    _access_token = None
    _token_expiry = None
    _token_lock = threading.Lock()
    
    def __new__(cls):
        """Ensure only one instance exists"""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super(ViyonapayService, cls).__new__(cls)
                    cls._instance._initialized = False
        return cls._instance
```

### 2. Thread-Safe Token Generation
```python
def generate_access_token(self, force_refresh=False):
    """Generate token with thread-safe locking"""
    with self._token_lock:
        # Check if token is still valid
        if not force_refresh and self._access_token and self._token_expiry:
            if datetime.now() < self._token_expiry:
                return self._access_token
        
        # Generate new token (invalidates all previous tokens)
        # ... token generation logic ...
        
        # Store at CLASS level (shared across all instances)
        self._access_token = token
        self._token_expiry = expiry_time
```

### 3. Updated All Import Locations

**viyonapay_routes.py**:
```python
# Before
from viyonapay_service import ViyonapayService
viyonapay_service = ViyonapayService()

# After
from viyonapay_service import viyonapay_service  # Use singleton
```

**async_helpers.py**:
```python
# Before
from viyonapay_service import ViyonapayService
service = ViyonapayService()

# After
from viyonapay_service import viyonapay_service  # Use singleton
```

## Benefits

1. **Single Token**: Only one token exists across the entire application
2. **Thread-Safe**: Multiple concurrent requests won't generate conflicting tokens
3. **Automatic Reuse**: Token is reused until it expires (29 minutes)
4. **No Invalidation**: No accidental token invalidation from multiple instances

## Testing

To verify the fix works:

```bash
# Test 1: Multiple concurrent requests should use the same token
python3 backend/test_viyonapay_concurrent.py

# Test 2: Token should be reused within 29 minutes
python3 backend/test_viyonapay_token_reuse.py

# Test 3: Create multiple payin orders in quick succession
python3 backend/test_viyonapay_multiple_orders.py
```

## Monitoring

Watch for these log messages:
- `✓ Using cached access token (expires in Xs)` - Token reuse (good)
- `🔑 Generating new VIYONAPAY access token` - New token generation
- `⚠️ All previous tokens are now INVALID` - Warning when new token is generated

## Important Notes

1. **Never create new instances**: Always import the singleton instance
2. **Token expiry**: Set to 29 minutes (30 min - 60 sec safety buffer)
3. **Thread safety**: The `_token_lock` prevents race conditions
4. **Force refresh**: Use `force_refresh=True` only when absolutely necessary

## Files Modified

1. `backend/viyonapay_service.py` - Implemented singleton pattern
2. `backend/viyonapay_routes.py` - Updated to use singleton
3. `backend/async_helpers.py` - Updated to use singleton

## Date
March 30, 2026
