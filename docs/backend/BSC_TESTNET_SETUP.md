# BSC Testnet Setup Guide

This guide explains how to test the Smart Account backend on BSC Testnet using Pimlico's ERC-4337 infrastructure.

## Overview

The backend uses:
- **Pimlico's SimpleAccountFactory**: Pre-deployed ERC-4337 factory contract
- **ERC-4337 EntryPoint**: Standard EntryPoint contract (same address on all chains)
- **USDC on Testnet**: Uses USDC instead of USDT on BSC testnet

## Contract Addresses

### BSC Testnet (Chain ID: 97)

| Contract | Address | Source |
|----------|---------|--------|
| **EntryPoint** | `0x5FF137D4b0FDCD49DcA30c7CF57E578a026d2789` | ERC-4337 Standard |
| **SimpleAccountFactory** | `0x9406Cc6185a346906296840746125a0E44976454` | Pimlico |
| **USDC Token** | `0x31873b5804bABE258d6ea008f55e08DD00b7d51E` | Testnet Token |

### BSC Mainnet (Chain ID: 56)

| Contract | Address | Source |
|----------|---------|--------|
| **EntryPoint** | `0x5FF137D4b0FDCD49DcA30c7CF57E578a026d2789` | ERC-4337 Standard |
| **SimpleAccountFactory** | `0x9406Cc6185a346906296840746125a0E44976454` | Pimlico |
| **USDT Token** | `0x55d398326f99059fF775485246999027B3197955` | BSC Mainnet |

## Environment Variables

Add these to your `.env.local`:

```bash
# Service account private key (for funding gas fees on testnet)
# Create a test wallet and fund it with testnet BNB
SERVICE_ACCOUNT_PRIVATE_KEY=0x...

# Optional: Override factory address if using custom factory
# NEXT_PUBLIC_SMART_ACCOUNT_FACTORY_ADDRESS=0x...

# Token addresses (already configured, but can override)
NEXT_PUBLIC_USDT_TOKEN_ADDRESS=0x55d398326f99059fF775485246999027B3197955
NEXT_PUBLIC_USDC_TESTNET_ADDRESS=0x31873b5804bABE258d6ea008f55e08DD00b7d51E
```

## Setup Steps

### 1. Get Testnet BNB

1. Visit [BSC Testnet Faucet](https://testnet.bnbchain.org/faucet-smart)
2. Enter your service account address
3. Request testnet BNB (you'll need this to fund user smart accounts)

### 2. Get Testnet USDC

The backend uses USDC on testnet. You can get testnet USDC from:
- [Orderly Testnet Faucet](https://testnet-operator-evm.orderly.org/v1/faucet/usdc)
- Or swap testnet BNB for USDC on testnet DEX

### 3. Configure Service Account

1. Create a new wallet for the service account (or use an existing test wallet)
2. Fund it with testnet BNB (at least 0.1 BNB for testing)
3. Add the private key to `.env.local`:

```bash
SERVICE_ACCOUNT_PRIVATE_KEY=0x...
```

⚠️ **Security Note**: Never commit this private key to git. Use `.env.local` which is git-ignored.

### 4. Test Smart Account Creation

```typescript
// In your frontend or test script
const response = await fetch('/api/smart-account/create', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    eoaAddress: '0x...', // Your test wallet address
    chainId: 97, // BSC Testnet
    userAgent: navigator.userAgent,
  }),
});

const data = await response.json();
console.log('Smart Account:', data.smartAccount);
```

### 5. Test Conversion (USDC to Smart Account)

```typescript
// First, ensure your EOA has USDC
// Then prepare conversion
const response = await fetch('/api/smart-account/convert', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    eoaAddress: '0x...',
    chainId: 97,
    amount: '10.0', // Amount in USDC (optional, defaults to all)
  }),
});

const data = await response.json();
console.log('Conversion prepared:', data);
// data.transferTransaction contains the transaction to sign
```

### 6. Test Withdrawal (USDC from Smart Account)

```typescript
const response = await fetch('/api/smart-account/withdraw', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    eoaAddress: '0x...',
    chainId: 97,
    withdrawAll: true, // Withdraw all USDC
  }),
});

const data = await response.json();
console.log('Withdrawal prepared:', data);
// data.userOperation contains the UserOperation to sign and submit
```

## Testing Flow

### Complete Test Scenario

1. **Connect Wallet** (MetaMask or Trust Wallet on BSC Testnet)
2. **Create Smart Account**
   ```bash
   POST /api/smart-account/create
   ```
3. **Get Testnet USDC** (from faucet or swap)
4. **Check Conversion Status**
   ```bash
   GET /api/smart-account/convert?eoaAddress=0x...&chainId=97
   ```
5. **Convert USDC to Smart Account**
   - If no gas → System funds 0.001 BNB automatically
   - User signs USDC transfer transaction
   - USDC transferred to smart account
6. **Withdraw USDC from Smart Account**
   - System prepares UserOperation
   - User signs and submits UserOperation
   - USDC transferred back to EOA

## Pimlico Bundler (Optional)

For submitting UserOperations, you can use Pimlico's bundler:

```typescript
// BSC Testnet Bundler URL
const BUNDLER_URL = 'https://api.pimlico.io/v2/97/rpc?apikey=YOUR_API_KEY';

// Submit UserOperation
const response = await fetch(BUNDLER_URL, {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    jsonrpc: '2.0',
    id: 1,
    method: 'eth_sendUserOperation',
    params: [userOperation, entryPointAddress],
  }),
});
```

Get your Pimlico API key from: https://dashboard.pimlico.io

## Verification

### Verify Smart Account on BSCScan

1. Go to [BSC Testnet Explorer](https://testnet.bscscan.com)
2. Search for your smart account address
3. Check:
   - Contract code (should show SimpleAccount contract)
   - Token balances (USDC balance)
   - Transaction history

### Verify Factory Contract

- Factory: https://testnet.bscscan.com/address/0x9406Cc6185a346906296840746125a0E44976454
- EntryPoint: https://testnet.bscscan.com/address/0x5FF137D4b0FDCD49DcA30c7CF57E578a026d2789

## Troubleshooting

### Error: "Service account not configured"
- Make sure `SERVICE_ACCOUNT_PRIVATE_KEY` is set in `.env.local`
- Restart your dev server after adding the env var

### Error: "Service account has insufficient balance"
- Fund your service account with testnet BNB
- Visit: https://testnet.bnbchain.org/faucet-smart

### Error: "Smart account not found"
- Make sure you've created the smart account first
- Check that you're using the correct chain ID (97 for testnet)

### Error: "No USDT balance" (on testnet)
- On testnet, the system uses USDC, not USDT
- Make sure your wallet has USDC on BSC testnet
- Get USDC from the faucet or swap BNB for USDC

### Gas Funding Not Working
- Check service account has sufficient BNB
- Verify the funding transaction on BSCScan
- Check that the smart account address is correct

## Next Steps

1. ✅ Test on BSC Testnet
2. ✅ Verify all operations work correctly
3. ✅ Monitor gas costs and optimize
4. ✅ Deploy to BSC Mainnet when ready

## Resources

- [Pimlico Documentation](https://docs.pimlico.io/)
- [ERC-4337 Specification](https://eips.ethereum.org/EIPS/eip-4337)
- [BSC Testnet Explorer](https://testnet.bscscan.com)
- [BSC Testnet Faucet](https://testnet.bnbchain.org/faucet-smart)


