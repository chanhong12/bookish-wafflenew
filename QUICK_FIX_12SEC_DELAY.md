# ⚡ Quick Fix: 12-Second API Delay

## Problem
First API request takes 12+ seconds due to Next.js dev server cold start.

## Solution: Automatic Route Warmup

I've added automatic route warmup that runs when you start the server!

### Option 1: Use the Updated `start.sh` (Recommended)

```bash
./start.sh
```

The script now automatically:
1. Starts the dev server
2. Waits for it to be ready
3. **Warms up all API routes** (prevents 12s delay)
4. Routes are ready in < 0.1s after warmup

### Option 2: Manual Warmup

If you're using `npm run dev` directly:

```bash
# Terminal 1: Start server
npm run dev

# Terminal 2: After server starts, warm up routes
npm run warmup
```

### Option 3: Use Dev Script with Auto-Warmup

```bash
npm run dev:warm
```

## What Changed

1. **Dynamic Imports**: Heavy dependencies (viem, conversion-service) only load when needed
2. **Warmup Script**: `scripts/warmup-api-routes.js` pre-compiles routes
3. **Updated start.sh**: Automatically warms up routes after server starts

## Performance

**Before:**
- First request: 12-17 seconds ❌
- Subsequent: < 0.1 seconds ✅

**After Warmup:**
- All requests: < 0.1 seconds ✅✅

## Testing

After warmup, test your API:

```bash
# Should be instant (< 0.1s)
time curl "http://localhost:3000/api/smart-account/convert?eoaAddress=0x5E952C8fE763696842bb637861a91d08B237c2a3&chainId=97"
```

## Notes

- Warmup only needed once per server restart
- Subsequent requests are always fast
- Production builds don't have this issue (pre-compiled)


