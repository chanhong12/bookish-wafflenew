#!/bin/bash

# RVMplus Dapps - Start Script
# This script sets up and starts the development server

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}╔════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║   RVMplus Dapps - Start Script        ║${NC}"
echo -e "${BLUE}╚════════════════════════════════════════╝${NC}"
echo ""

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo -e "${RED}❌ Node.js is not installed${NC}"
    echo "Please install Node.js 18+ from https://nodejs.org/"
    exit 1
fi

# Check Node.js version
NODE_VERSION=$(node -v | cut -d'v' -f2 | cut -d'.' -f1)
if [ "$NODE_VERSION" -lt 18 ]; then
    echo -e "${RED}❌ Node.js version 18+ is required${NC}"
    echo "Current version: $(node -v)"
    exit 1
fi

echo -e "${GREEN}✅ Node.js $(node -v) detected${NC}"

# Check if npm is installed
if ! command -v npm &> /dev/null; then
    echo -e "${RED}❌ npm is not installed${NC}"
    exit 1
fi

echo -e "${GREEN}✅ npm $(npm -v) detected${NC}"
echo ""

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo -e "${YELLOW}📦 Installing dependencies...${NC}"
    npm install
    echo -e "${GREEN}✅ Dependencies installed${NC}"
    echo ""
else
    echo -e "${GREEN}✅ Dependencies already installed${NC}"
    echo ""
fi

# Check for .env.local file
if [ ! -f ".env.local" ]; then
    echo -e "${YELLOW}⚠️  .env.local file not found${NC}"
    echo ""
    echo "Creating .env.local from template..."
    
    # Create .env.local with basic template
    cat > .env.local << EOF
# Privy Authentication
NEXT_PUBLIC_PRIVY_APP_ID=your-privy-app-id-here
NEXT_PUBLIC_PRIVY_CLIENT_ID=your-privy-client-id-here

# WalletConnect
NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID=your-walletconnect-project-id-here

# Token Addresses - Ethereum Sepolia
NEXT_PUBLIC_USDC_TESTNET_ADDRESS=0xcac524bca292aaade2df8a05cc58f0a65b1b3bb9
NEXT_PUBLIC_USD1_TOKEN_ADDRESS=0x0E09FaBB73Bd3Ade0a17ECC321fD13a19e81cE82

# Smart Account Backend (for testing on Sepolia)
# SERVICE_ACCOUNT_PRIVATE_KEY=0x... # Add your test wallet private key here
# NEXT_PUBLIC_SMART_ACCOUNT_FACTORY_ADDRESS=0x... # Optional: override factory address
EOF
    
    echo -e "${GREEN}✅ Created .env.local${NC}"
    echo -e "${YELLOW}⚠️  Please edit .env.local and add your API keys${NC}"
    echo ""
    echo "Required environment variables:"
    echo "  - NEXT_PUBLIC_PRIVY_APP_ID (get from https://privy.io)"
    echo "  - NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID (get from https://cloud.reown.com)"
    echo ""
    echo "Optional (for Smart Account testing on Sepolia):"
    echo "  - SERVICE_ACCOUNT_PRIVATE_KEY (test wallet private key)"
    echo ""
    read -p "Press Enter to continue after updating .env.local, or Ctrl+C to exit..."
    echo ""
fi

# Check for required environment variables
echo -e "${BLUE}🔍 Checking environment variables...${NC}"

MISSING_VARS=()
INVALID_VARS=()

# Check Privy App ID
if [ -f ".env.local" ]; then
    PRIVY_APP_ID=$(grep "^NEXT_PUBLIC_PRIVY_APP_ID=" .env.local 2>/dev/null | cut -d'=' -f2 | tr -d '"' | tr -d "'")
    
    if [ -z "$PRIVY_APP_ID" ] || [ "$PRIVY_APP_ID" = "your-privy-app-id-here" ] || [ "$PRIVY_APP_ID" = "" ]; then
        MISSING_VARS+=("NEXT_PUBLIC_PRIVY_APP_ID")
    elif [ ${#PRIVY_APP_ID} -lt 10 ]; then
        INVALID_VARS+=("NEXT_PUBLIC_PRIVY_APP_ID (too short, likely invalid)")
    fi
fi

# Check WalletConnect Project ID
if [ -f ".env.local" ]; then
    WC_PROJECT_ID=$(grep "^NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID=" .env.local 2>/dev/null | cut -d'=' -f2 | tr -d '"' | tr -d "'")
    
    if [ -z "$WC_PROJECT_ID" ] || [ "$WC_PROJECT_ID" = "your-walletconnect-project-id-here" ] || [ "$WC_PROJECT_ID" = "" ]; then
        MISSING_VARS+=("NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID")
    fi
fi

if [ ${#MISSING_VARS[@]} -gt 0 ] || [ ${#INVALID_VARS[@]} -gt 0 ]; then
    if [ ${#MISSING_VARS[@]} -gt 0 ]; then
        echo -e "${YELLOW}⚠️  Missing environment variables:${NC}"
        for var in "${MISSING_VARS[@]}"; do
            echo -e "   - ${var}"
        done
        echo ""
    fi
    
    if [ ${#INVALID_VARS[@]} -gt 0 ]; then
        echo -e "${RED}❌ Invalid environment variables:${NC}"
        for var in "${INVALID_VARS[@]}"; do
            echo -e "   - ${var}"
        done
        echo ""
    fi
    
    echo -e "${YELLOW}📝 Quick Fix:${NC}"
    echo "   1. Get Privy App ID from: https://privy.io"
    echo "   2. Get WalletConnect Project ID from: https://cloud.reown.com"
    echo "   3. Update .env.local with your values"
    echo ""
    echo -e "${YELLOW}⚠️  The app will start but Privy features will be disabled.${NC}"
    echo "   You can still use MetaMask and WalletConnect."
    echo ""
    read -p "Press Enter to continue anyway, or Ctrl+C to fix .env.local first..."
    echo ""
else
    echo -e "${GREEN}✅ Environment variables configured${NC}"
    echo ""
fi

# Check if Smart Account backend is configured (optional)
if grep -q "SERVICE_ACCOUNT_PRIVATE_KEY=0x" .env.local 2>/dev/null; then
    echo -e "${GREEN}✅ Smart Account backend configured${NC}"
    echo ""
else
    echo -e "${YELLOW}ℹ️  Smart Account backend not configured (optional)${NC}"
    echo "   To test Smart Account features on Sepolia, add:"
    echo "   SERVICE_ACCOUNT_PRIVATE_KEY=0x... to .env.local"
    echo ""
fi

# Display network info
echo -e "${BLUE}📡 Network Configuration:${NC}"
echo "   - Ethereum Sepolia (Chain ID: 11155111)"
echo ""

# Start the development server
echo -e "${GREEN}🚀 Starting development server...${NC}"
echo ""
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${GREEN}Server will be available at:${NC}"
echo -e "   ${BLUE}http://localhost:3000${NC}"
echo ""
echo -e "${YELLOW}Press Ctrl+C to stop the server${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

# Start dev server in background and warm up routes
npm run dev &
DEV_PID=$!

# Wait for server to be ready, then warm up routes
echo -e "${YELLOW}⏳ Waiting for server to start...${NC}"
sleep 5

# Check if server is ready
for i in {1..10}; do
    if curl -s http://localhost:3000 > /dev/null 2>&1; then
        echo -e "${GREEN}✅ Server is ready!${NC}"
        echo -e "${BLUE}🔥 Warming up API routes (this prevents 12s delays on first request)...${NC}"
        node scripts/warmup-api-routes.js 2>/dev/null || echo -e "${YELLOW}⚠️  Warmup script not available, routes will warm up on first use${NC}"
        echo ""
        break
    fi
    sleep 1
done

# Bring dev server to foreground
wait $DEV_PID

