# Quick Start Guide

## Using the Start Script

The easiest way to get started is using the provided `start.sh` script:

```bash
./start.sh
```

This script will:
- ✅ Check Node.js and npm versions
- ✅ Install dependencies if needed
- ✅ Create `.env.local` if it doesn't exist
- ✅ Check for required environment variables
- ✅ Start the development server

## Manual Setup

If you prefer to set up manually:

### 1. Install Dependencies

```bash
npm install
```

### 2. Configure Environment Variables

Create `.env.local` file:

```bash
cp .env.example .env.local  # If .env.example exists
# Or create manually
```

Required variables:
```bash
NEXT_PUBLIC_PRIVY_APP_ID=your-privy-app-id
NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID=your-walletconnect-project-id
```

Optional (for Smart Account testing):
```bash
SERVICE_ACCOUNT_PRIVATE_KEY=0x... # Test wallet private key
```

### 3. Start Development Server

```bash
npm run dev
```

The app will be available at `http://localhost:3000`

## Getting API Keys

### Privy App ID
1. Go to https://privy.io
2. Sign up / Log in
3. Create a new app
4. Copy the App ID

### WalletConnect Project ID
1. Go to https://cloud.reown.com
2. Sign up / Log in
3. Create a new project
4. Copy the Project ID

## Testing Smart Account Features

To test Smart Account features on BSC testnet:

1. **Get Testnet BNB**
   - Visit: https://testnet.bnbchain.org/faucet-smart
   - Enter your service account address

2. **Get Testnet USDC**
   - Visit: https://testnet-operator-evm.orderly.org/v1/faucet/usdc
   - Or use the faucet in the app

3. **Add Service Account**
   - Create a test wallet
   - Add private key to `.env.local`:
     ```bash
     SERVICE_ACCOUNT_PRIVATE_KEY=0x...
     ```

4. **Test the API**
   - Create smart account: `POST /api/smart-account/create`
   - Convert USDC: `POST /api/smart-account/convert`
   - Withdraw USDC: `POST /api/smart-account/withdraw`

See [BSC Testnet Setup Guide](./docs/backend/BSC_TESTNET_SETUP.md) for detailed instructions.

## Troubleshooting

### Port 3000 already in use
```bash
# Kill process on port 3000
lsof -ti:3000 | xargs kill -9

# Or use a different port
PORT=3001 npm run dev
```

### Dependencies not installing
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install
```

### Environment variables not loading
- Make sure `.env.local` exists in the project root
- Restart the dev server after changing `.env.local`
- Check that variable names start with `NEXT_PUBLIC_` for client-side access

## Available Scripts

- `npm run dev` - Start development server
- `npm run build` - Build for production
- `npm run start` - Start production server
- `npm run lint` - Run ESLint
- `npm run type-check` - Run TypeScript type checking
- `npm test` - Run tests

## Need Help?

- Check [Documentation](./docs/README.md)
- See [Troubleshooting Guide](./docs/troubleshooting/)
- Review [Backend Setup](./docs/backend/BSC_TESTNET_SETUP.md)


