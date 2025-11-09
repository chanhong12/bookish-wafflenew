# BSC Testnet Token Information

## Conversion Token on BSC Testnet

### Token Used: **USDC** (USD Coin)

**Contract Address:**
```
0x31873b5804bABE258d6ea008f55e08DD00b7d51E
```

**Token Details:**
- **Symbol**: USDC
- **Name**: USD Coin (Testnet)
- **Decimals**: 18
- **Network**: BSC Testnet (Chain ID: 97)
- **Type**: ERC-20 Token

### Environment Variable

```bash
NEXT_PUBLIC_USDC_TESTNET_ADDRESS=0x31873b5804bABE258d6ea008f55e08DD00b7d51E
```

## Token Comparison

| Network | Chain ID | Token | Address |
|---------|----------|-------|---------|
| **BSC Mainnet** | 56 | **USDT** | `0x55d398326f99059fF775485246999027B3197955` |
| **BSC Testnet** | 97 | **USDC** | `0x31873b5804bABE258d6ea008f55e08DD00b7d51E` |

## Why USDC on Testnet?

- BSC Testnet doesn't have official USDT
- USDC is available on BSC Testnet via faucet
- USDC has 18 decimals (same as USDT on BSC mainnet)
- Easy to get from testnet faucets

## Getting Testnet USDC

### Option 1: Orderly Testnet Faucet

```bash
curl -X POST https://testnet-operator-evm.orderly.org/v1/faucet/usdc \
  -H "Content-Type: application/json" \
  -d '{
    "chain_id": "97",
    "user_address": "YOUR_WALLET_ADDRESS",
    "broker_id": "demo"
  }'
```

### Option 2: Use the App Faucet

The app has a built-in faucet on the swap page that provides testnet USDC.

## Verification

Check the token on BSCScan Testnet:
- **USDC**: https://testnet.bscscan.com/token/0x31873b5804bABE258d6ea008f55e08DD00b7d51E

## Code Reference

The token address is automatically selected based on chain ID:

```typescript
// lib/backend/smart-account-service.ts
function getTokenAddress(chainId: number): Address {
  if (chainId === 56) {
    // BSC Mainnet - USDT
    return '0x55d398326f99059fF775485246999027B3197955';
  } else {
    // BSC Testnet - USDC
    return '0x31873b5804bABE258d6ea008f55e08DD00b7d51E';
  }
}
```

## Important Notes

1. **Decimals**: Both USDT (mainnet) and USDC (testnet) use 18 decimals on BSC
2. **Conversion**: The UI shows "USDT" but on testnet it's actually USDC
3. **Faucet**: You can get free testnet USDC from the Orderly faucet
4. **Balance**: Check your USDC balance on testnet using the token address above


