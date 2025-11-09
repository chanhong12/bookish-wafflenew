# Troubleshooting API 404 Errors

## Problem
Getting 404 errors when accessing `/api/smart-account/*` routes.

## Solutions

### 1. Restart the Development Server

The most common cause is that Next.js hasn't picked up the new API routes:

```bash
# Stop the server (Ctrl+C)
# Then restart
npm run dev
```

### 2. Check if API Routes are Working

Test the API with a simple endpoint:

```bash
# Test basic API
curl http://localhost:3000/api/test

# Should return:
# {"success":true,"message":"API routes are working!","timestamp":"..."}
```

### 3. Verify Route Files Exist

```bash
ls -la app/api/smart-account/*/route.ts
```

Should show:
- `app/api/smart-account/create/route.ts`
- `app/api/smart-account/convert/route.ts`
- `app/api/smart-account/withdraw/route.ts`

### 4. Check for Compilation Errors

Look for TypeScript or compilation errors in the terminal:

```bash
npm run type-check
```

### 5. Clear Next.js Cache

Sometimes Next.js cache can cause issues:

```bash
rm -rf .next
npm run dev
```

### 6. Verify Environment Variables

Make sure `.env.local` exists and has the required variables:

```bash
cat .env.local | grep WALLETCONNECT
```

Should show:
```
NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID=1478687c5ec68d46a47d17c941950005
```

### 7. Check Browser Console

The 404 errors in the browser console will show the exact URL being requested. Verify:
- URL is correct: `http://localhost:3000/api/smart-account/create`
- Server is running on port 3000
- No CORS errors

### 8. Test with curl

Test the API directly:

```bash
# Test create endpoint
curl -X POST http://localhost:3000/api/smart-account/create \
  -H "Content-Type: application/json" \
  -d '{"eoaAddress":"0x5E952C8fE763696842bb637861a91d08B237c2a3","chainId":97}'
```

### 9. Check Next.js Logs

Look at the terminal where `npm run dev` is running for any errors or warnings.

## Common Issues

### Issue: Routes return 404 even after restart
**Solution**: Check that route files export `GET` and/or `POST` functions correctly.

### Issue: "Cannot find module" errors
**Solution**: Make sure all dependencies are installed:
```bash
npm install
```

### Issue: TypeScript errors preventing compilation
**Solution**: Fix TypeScript errors or temporarily ignore them:
```bash
# Check for errors
npm run type-check
```

## Quick Fix Checklist

- [ ] Restart dev server (`npm run dev`)
- [ ] Check `/api/test` works
- [ ] Verify route files exist
- [ ] Clear `.next` cache
- [ ] Check for compilation errors
- [ ] Verify environment variables
- [ ] Test with curl

## Still Not Working?

1. Check Next.js version compatibility
2. Verify you're using Next.js 14+ (App Router)
3. Check if there are any middleware interfering
4. Look for any custom server configuration


