#!/bin/bash

# Warmup API Routes Script
# Pre-compiles API routes to avoid cold start delays

echo "🔥 Warming up API routes..."
echo ""

# Wait for server to be ready
sleep 3

# Warm up routes
curl -s http://localhost:3000/api/test > /dev/null &
curl -s "http://localhost:3000/api/smart-account/create?eoaAddress=0x0000000000000000000000000000000000000000&chainId=11155111" > /dev/null &
curl -s "http://localhost:3000/api/smart-account/convert?eoaAddress=0x0000000000000000000000000000000000000000&chainId=11155111" > /dev/null &
curl -s "http://localhost:3000/api/smart-account/withdraw?eoaAddress=0x0000000000000000000000000000000000000000&chainId=11155111" > /dev/null &

wait

echo "✅ API routes warmed up!"
echo ""


