#!/bin/bash

# Check API Routes Setup
# This script helps diagnose why API routes return 404

echo "🔍 Checking API Routes Setup..."
echo ""

# Check if server is running
echo "1. Checking if dev server is running..."
if curl -s http://localhost:3000 > /dev/null 2>&1; then
    echo "   ✅ Server is running on port 3000"
else
    echo "   ❌ Server is NOT running!"
    echo "   Please start with: npm run dev"
    exit 1
fi
echo ""

# Test basic API route
echo "2. Testing /api/test route..."
TEST_RESPONSE=$(curl -s http://localhost:3000/api/test 2>&1)
if echo "$TEST_RESPONSE" | grep -q "success"; then
    echo "   ✅ /api/test is working"
    echo "   Response: $TEST_RESPONSE"
else
    echo "   ❌ /api/test returned: $TEST_RESPONSE"
    echo "   This means API routes are not being recognized!"
fi
echo ""

# Check route files
echo "3. Checking route files exist..."
if [ -f "app/api/smart-account/create/route.ts" ]; then
    echo "   ✅ app/api/smart-account/create/route.ts exists"
else
    echo "   ❌ Route file missing!"
fi

if [ -f "app/api/smart-account/convert/route.ts" ]; then
    echo "   ✅ app/api/smart-account/convert/route.ts exists"
else
    echo "   ❌ Route file missing!"
fi

if [ -f "app/api/smart-account/withdraw/route.ts" ]; then
    echo "   ✅ app/api/smart-account/withdraw/route.ts exists"
else
    echo "   ❌ Route file missing!"
fi
echo ""

# Check for .next directory
echo "4. Checking Next.js build..."
if [ -d ".next" ]; then
    echo "   ✅ .next directory exists"
    if [ -d ".next/server/app/api" ]; then
        echo "   ✅ API routes compiled in .next"
    else
        echo "   ⚠️  API routes not found in .next (might need restart)"
    fi
else
    echo "   ⚠️  .next directory doesn't exist (server might not have compiled yet)"
fi
echo ""

# Check for compilation errors
echo "5. Checking for TypeScript errors..."
if npm run type-check > /tmp/ts-errors.log 2>&1; then
    echo "   ✅ No TypeScript errors"
else
    echo "   ⚠️  TypeScript errors found (check /tmp/ts-errors.log)"
    echo "   First few errors:"
    head -10 /tmp/ts-errors.log
fi
echo ""

echo "📝 Recommendations:"
echo "   1. If /api/test doesn't work, restart the dev server"
echo "   2. Clear .next cache: rm -rf .next && npm run dev"
echo "   3. Check terminal where 'npm run dev' is running for errors"
echo ""


