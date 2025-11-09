# Smart Account Backend Core

This directory contains the backend core services for managing smart accounts for wallets that don't natively support smart accounts (Binance Wallet, Trust Wallet, etc.).

## Overview

The backend core provides:
1. **Smart Account Management**: Auto-create and link smart accounts for users
2. **Conversion/Reload Service**: Convert USDT from EOA to Smart Account with automatic gas funding
3. **Withdrawal Service**: Withdraw USDT from Smart Account back to user's EOA wallet
4. **Storage Service**: Persist smart account data (currently in-memory, replace with database in production)

## Architecture

```
lib/backend/
├── smart-account-service.ts    # Core smart account operations
├── conversion-service.ts        # USDT conversion with gas funding
├── withdrawal-service.ts        # USDT withdrawal from smart account
└── storage-service.ts           # Data persistence layer

app/api/smart-account/
├── create/route.ts              # Create/link smart account API
├── convert/route.ts             # Convert USDT API
└── withdraw/route.ts            # Withdraw USDT API

hooks/
└── useSmartAccountBackend.ts    # React hook for frontend integration
```

## Features

### 1. Auto-Create and Link Smart Accounts

When a user connects with a wallet that doesn't support smart accounts (Binance Wallet, Trust Wallet), the system automatically:
- Detects the wallet type
- Creates a smart account address (deterministic via CREATE2)
- Links the EOA to the smart account
- Stores the mapping for future use

**API Endpoint**: `POST /api/smart-account/create`

```typescript
const response = await fetch('/api/smart-account/create', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    eoaAddress: '0x...',
    chainId: 56,
    userAgent: navigator.userAgent,
  }),
});
```

### 2. Convert/Reload USDT to Smart Account

The conversion service:
- Detects if smart account has gas (BNB)
- If no gas and only USDT, automatically funds 0.001 BNB to smart account
- Prepares USDT transfer transaction from EOA to Smart Account
- Returns transaction data for user to sign

**API Endpoint**: `POST /api/smart-account/convert`

```typescript
const response = await fetch('/api/smart-account/convert', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    eoaAddress: '0x...',
    chainId: 56,
    amount: '100.0', // Optional: amount to convert (defaults to all)
  }),
});
```

**Flow**:
1. Check if smart account has gas
2. If no gas → Fund 0.001 BNB from service account
3. Prepare USDT transfer transaction
4. User signs transaction with their wallet
5. USDT transferred to smart account

### 3. Withdraw USDT from Smart Account

The withdrawal service:
- Checks smart account USDT balance
- Verifies smart account has gas for transaction
- Prepares ERC-4337 UserOperation for withdrawal
- Returns UserOperation for user to sign and submit

**API Endpoint**: `POST /api/smart-account/withdraw`

```typescript
const response = await fetch('/api/smart-account/withdraw', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    eoaAddress: '0x...',
    chainId: 56,
    amount: '50.0', // Optional: amount to withdraw
    withdrawAll: false, // Set to true to withdraw all USDT
  }),
});
```

## Environment Variables

Add these to your `.env.local`:

```bash
# Service account private key (for funding gas fees)
# MUST be kept secure - never commit to git
SERVICE_ACCOUNT_PRIVATE_KEY=0x...

# Smart Account Factory contract address (ERC-4337)
NEXT_PUBLIC_SMART_ACCOUNT_FACTORY_ADDRESS=0x...

# EntryPoint contract address (ERC-4337 standard)
NEXT_PUBLIC_ENTRYPOINT_ADDRESS=0x5FF137D4b0FDCD49DcA30c7CF57E578a026d2789

# USDT contract address on BSC
NEXT_PUBLIC_USDT_TOKEN_ADDRESS=0x55d398326f99059fF775485246999027B3197955
```

## Usage Example

### Frontend Integration

```typescript
import { useSmartAccountBackend } from '@/hooks/useSmartAccountBackend';

function MyComponent() {
  const { 
    createSmartAccount,
    checkConversionStatus,
    prepareConversion,
    prepareWithdrawal,
  } = useSmartAccountBackend();

  // Create smart account on wallet connect
  const handleConnect = async () => {
    const smartAccount = await createSmartAccount();
    console.log('Smart Account:', smartAccount);
  };

  // Convert USDT to smart account
  const handleConvert = async () => {
    const status = await checkConversionStatus();
    if (status?.needsGasFunding) {
      console.log('Gas will be funded automatically');
    }
    
    const result = await prepareConversion();
    if (result?.transferTransaction) {
      // Sign and send transaction with user's wallet
      // Use wagmi's useWriteContract or useSendTransaction
    }
  };

  // Withdraw USDT from smart account
  const handleWithdraw = async () => {
    const result = await prepareWithdrawal(undefined, true); // Withdraw all
    if (result?.userOperation) {
      // Sign and submit UserOperation to bundler
      // This requires ERC-4337 bundler integration
    }
  };

  return (
    <div>
      <button onClick={handleConnect}>Create Smart Account</button>
      <button onClick={handleConvert}>Convert USDT</button>
      <button onClick={handleWithdraw}>Withdraw USDT</button>
    </div>
  );
}
```

## Production Considerations

### 1. Database Storage

Replace in-memory storage with a database:

```typescript
// lib/backend/storage-service.ts
export async function storeSmartAccount(smartAccount: SmartAccountInfo) {
  await db.smartAccounts.upsert({
    where: { 
      eoaAddress_chainId: { 
        eoaAddress: smartAccount.eoaAddress, 
        chainId: smartAccount.chainId 
      } 
    },
    update: smartAccount,
    create: smartAccount,
  });
}
```

### 2. Service Account Security

- Store `SERVICE_ACCOUNT_PRIVATE_KEY` in secure environment variable
- Use a dedicated wallet with limited funds
- Monitor service account balance
- Set up alerts for low balance

### 3. Gas Funding Limits

Implement rate limiting and spending limits:

```typescript
// Prevent abuse
const MAX_GAS_FUNDING_PER_USER = parseUnits('0.01', 18); // 0.01 BNB max
const MAX_GAS_FUNDING_PER_DAY = parseUnits('1.0', 18); // 1 BNB per day total
```

### 4. Error Handling

Add comprehensive error handling and logging:

```typescript
try {
  // Operation
} catch (error) {
  logger.error('Operation failed', { error, context });
  // Notify monitoring service
  // Return user-friendly error message
}
```

### 5. Smart Account Factory

Deploy or use an existing ERC-4337 Smart Account Factory:
- [Safe Account Factory](https://github.com/safe-global/safe-contracts)
- [Kernel Account Factory](https://github.com/zerodevapp/kernel)
- Custom factory contract

## Testing

Test the services on BSC Testnet first:

```bash
# Set testnet chain ID
chainId: 97

# Use testnet USDT address
NEXT_PUBLIC_USDT_TOKEN_ADDRESS=0x... # Testnet USDT
```

## Security Notes

⚠️ **Important Security Considerations**:

1. **Private Key Security**: Never expose `SERVICE_ACCOUNT_PRIVATE_KEY`
2. **Rate Limiting**: Implement rate limiting on API endpoints
3. **Input Validation**: Always validate user inputs
4. **Gas Funding Limits**: Set maximum funding limits per user/day
5. **Smart Contract Audits**: Audit smart account factory contracts before mainnet
6. **Monitoring**: Monitor service account balance and transaction patterns

## Next Steps

1. Deploy Smart Account Factory contract
2. Set up database for persistent storage
3. Configure service account with limited funds
4. Implement rate limiting and monitoring
5. Test on BSC Testnet
6. Deploy to BSC Mainnet


