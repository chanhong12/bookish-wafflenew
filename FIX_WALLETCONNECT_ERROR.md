# Fix WalletConnect Project ID Error

## Error Messages

```
GET https://api.web3modal.org/appkit/v1/project-limits?projectId=your-walletconnect-project-id-here 403 (Forbidden)
POST https://rpc.walletconnect.org/v1/?projectId=your-walletconnect-project-id-here 401 (Unauthorized)
```

## Problem

The WalletConnect Project ID is set to a placeholder value `your-walletconnect-project-id-here` instead of a real project ID.

## Quick Fix

### Option 1: Use the Default Project ID (Quickest)

The code already has a fallback. Just make sure your `.env.local` doesn't have the placeholder:

1. **Check your `.env.local` file:**
   ```bash
   cat .env.local | grep WALLETCONNECT
   ```

2. **If it shows the placeholder, either:**
   - Remove the line entirely (will use default)
   - Or set it to the default value:
     ```bash
     NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID=1478687c5ec68d46a47d17c941950005
     ```

3. **Restart the dev server:**
   ```bash
   # Stop server (Ctrl+C)
   npm run dev
   ```

### Option 2: Get Your Own Project ID (Recommended for Production)

1. **Sign up at Reown (formerly WalletConnect Cloud)**
   - Go to: https://cloud.reown.com
   - Create an account or log in

2. **Create a New Project**
   - Click "Create Project"
   - Give it a name (e.g., "RVMplus Dapps")
   - Select your project

3. **Copy Your Project ID**
   - You'll see your Project ID in the dashboard
   - It looks like: `a1b2c3d4e5f6g7h8i9j0k1l2m3n4o5p6`

4. **Update `.env.local`**
   ```bash
   NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID=your-actual-project-id-here
   ```

5. **Restart the dev server**
   ```bash
   npm run dev
   ```

## Verify Fix

After restarting, check the browser console. You should **NOT** see:
- ❌ `projectId=your-walletconnect-project-id-here`
- ❌ 403 Forbidden errors
- ❌ 401 Unauthorized errors

Instead, you should see:
- ✅ No WalletConnect errors
- ✅ Wallet connection works normally

## Current Default Project ID

The code uses this default if no valid project ID is found:
```
1478687c5ec68d46a47d17c941950005
```

This is a shared/default project ID that should work for development, but for production you should get your own.

## Environment Variable Format

**Correct:**
```bash
NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID=1478687c5ec68d46a47d17c941950005
```

**Wrong:**
```bash
NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID=your-walletconnect-project-id-here  ❌
NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID=placeholder  ❌
NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID=  ❌
```

## Notes

- The project ID is **public** - it's safe to expose in client-side code
- You can use the default project ID for development/testing
- Get your own project ID for production deployments
- The error won't break the app, but WalletConnect features may not work properly


