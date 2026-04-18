# ViyonaPay 401 Token Error Fix

## Problem
Intermittent 401 Unauthorized errors when creating payment intents with ViyonaPay, even when using a cached token that appears valid.

### Error Pattern
```
Creating payin order for merchant 9540034848 using VIYONAPAY
✓ Using cached access token (expires in 1196s)
📤 Creating payment intent: https://core.viyonapay.com/v1/payin/create_intent
📦 Order ID: INSTVKA2IDKZCPRU
💰 Amount: ₹1000.0
📥 Response status: 401
❌ ViyonaPay Error: Payment intent creation failed
```

## Root Cause
ViyonaPay tokens can be invalidated server-side even if they haven't expired yet. This happens when:
- Another process/instance generates a new token (invalidates all previous tokens)
- Server-side token revocation
- Network timing issues during token generation

The original code cached tokens but didn't handle 401 errors by refreshing the token.

## Solution
Added automatic token refresh and retry logic for 401 errors:

1. When a 401 error is received, automatically refresh the token using `force_refresh=True`
2. Retry the request once with the new token
3. If still fails, return the error to the caller

### Changes Made

#### 1. `create_payin_order()` method
- Added retry loop that detects 401 responses
- Automatically refreshes token on first 401 error
- Retries request with fresh token
- Maximum 1 retry to avoid infinite loops

#### 2. `check_payment_status()` method
- Same retry logic for consistency
- Ensures status checks also handle token invalidation

### Code Pattern
```python
# Send request with automatic retry on 401
max_retries = 1
for attempt in range(max_retries + 1):
    response = requests.post(url, json=request_body, headers=headers, timeout=30)
    
    # If 401 and first attempt, refresh token and retry
    if response.status_code == 401 and attempt == 0:
        print(f"⚠️  Token rejected (401), refreshing token and retrying...")
        token = self.generate_access_token(force_refresh=True)
        if not token:
            return {'success': False, 'message': 'Failed to refresh access token'}
        
        # Update Authorization header with new token
        headers['Authorization'] = f'Bearer {token}'
        continue
    
    # Break on success or non-401 error
    break
```

## Benefits
- Automatic recovery from token invalidation
- No manual intervention required
- Maintains thread-safe token generation
- Single retry prevents infinite loops
- Clear logging for debugging

## Testing
To verify the fix works:
1. Monitor logs for "Token rejected (401), refreshing token and retrying..." messages
2. Verify successful payment creation after retry
3. Check that only one retry occurs per request

## Related Files
- `backend/viyonapay_service.py` - Main service with retry logic
- `backend/VIYONAPAY_TOKEN_FIX.md` - Original token singleton implementation
