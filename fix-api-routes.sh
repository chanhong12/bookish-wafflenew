#!/bin/bash

# Fix API Routes - Restart and Verify
# This script helps fix 404 errors for API routes

echo "🔧 Fixing API Routes..."
echo ""

# Check if .next exists
if [ -d ".next" ]; then
    echo "🗑️  Clearing Next.js cache..."
    rm -rf .next
    echo "✅ Cache cleared"
    echo ""
fi

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "📦 Installing dependencies..."
    npm install
    echo ""
fi

# Verify route files exist
echo "🔍 Verifying API route files..."
if [ -f "app/api/smart-account/create/route.ts" ] && \
   [ -f "app/api/smart-account/convert/route.ts" ] && \
   [ -f "app/api/smart-account/withdraw/route.ts" ]; then
    echo "✅ All API route files exist"
else
    echo "❌ Some API route files are missing!"
    exit 1
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "📝 Next steps:"
echo "   1. Make sure your dev server is stopped (Ctrl+C)"
echo "   2. Start the dev server: npm run dev"
echo "   3. Test the API: curl http://localhost:3000/api/test"
echo "   4. If still getting 404s, check the terminal for compilation errors"
echo ""


