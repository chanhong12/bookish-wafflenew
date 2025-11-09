# Smart Account Test Script

Python test script to automatically test smart account creation and management on BSC Testnet.

## Setup

### 1. Install Dependencies

```bash
cd tests
pip install -r requirements.txt
```

Or install individually:
```bash
pip install web3 eth-account requests
```

### 2. Get Test Wallet

Create a test wallet with some BSC Testnet BNB and USDC:

1. **Get Testnet BNB**:
   - Visit: https://testnet.bnbchain.org/faucet-smart
   - Enter your test wallet address
   - Request testnet BNB

2. **Get Testnet USDC**:
   - Visit: https://testnet-operator-evm.orderly.org/v1/faucet/usdc
   - Or use the faucet in the app

### 3. Start the API Server

Make sure your Next.js dev server is running:

```bash
npm run dev
```

The API should be available at `http://localhost:3000`

## Usage

### Basic Usage

```bash
python test_smart_account.py <your_private_key>
```

Example:
```bash
python test_smart_account.py 0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef
```

### What the Script Tests

1. ✅ **Smart Account Creation**
   - Creates a new smart account for your EOA
   - Links EOA to smart account

2. ✅ **Conversion Status Check**
   - Checks EOA USDC balance
   - Checks Smart Account USDC balance
   - Checks Smart Account BNB balance
   - Detects if gas funding is needed

3. ✅ **Withdrawal Status Check**
   - Checks Smart Account USDC balance
   - Verifies gas availability

4. ✅ **Conversion Preparation**
   - Prepares USDC transfer from EOA to Smart Account
   - Automatically funds gas if needed

5. ✅ **Withdrawal Preparation**
   - Prepares UserOperation for withdrawal
   - Returns transaction data for signing

## Example Output

```
============================================================
🧪 SMART ACCOUNT TEST SUITE - BSC TESTNET
============================================================

✅ Connected to BSC Testnet
📝 Test Wallet: 0x1234...5678
💰 Balance: 0.5 BNB

🔍 Fetching smart account info...
✅ Smart Account Found!
   Smart Account: 0xabcd...efgh

🔍 Checking conversion status...
✅ Conversion Status:
   Has Gas: True
   Has USDC: True
   EOA USDC: 100.0
   Smart Account USDC: 0.0
   Smart Account BNB: 0.001
   Needs Gas Funding: False

🔍 Checking withdrawal status...
✅ Withdrawal Status:
   Has Gas: True
   Has USDC: False
   Smart Account USDC: 0.0
   Can Withdraw: False

💡 EOA has USDC, testing conversion preparation...
🔄 Preparing conversion (all)...
✅ Conversion Prepared!
   To: 0x31873b5804bABE258d6ea008f55e08DD00b7d51E
   Gas Limit: 65000

============================================================
✅ TEST SUITE COMPLETED
============================================================
```

## Security Notes

⚠️ **IMPORTANT**:
- Never use a wallet with real funds for testing
- Never commit your private key to git
- Use a dedicated test wallet
- The private key is only used to identify your wallet address
- All transactions require your wallet signature (not automated)

## Troubleshooting

### Error: "API server is not running"
- Make sure `npm run dev` is running
- Check that the server is on port 3000

### Error: "Request failed"
- Check your internet connection
- Verify the API endpoints are correct
- Check server logs for errors

### Error: "No smart account found"
- This is normal if you haven't created one yet
- The script will create one automatically

### Error: "Insufficient balance"
- Make sure your test wallet has BNB for gas
- Get testnet BNB from the faucet

## Advanced Usage

### Test Specific Functions

You can modify the script to test specific functions:

```python
tester = SmartAccountTester("0x...")

# Only create smart account
smart_account = tester.create_smart_account()

# Only check status
status = tester.check_conversion_status()

# Only prepare conversion
result = tester.prepare_conversion("10.0")  # Convert 10 USDC
```

### Custom Configuration

Edit the script to change:
- `BSC_TESTNET_RPC`: RPC endpoint
- `API_BASE_URL`: API server URL
- `CHAIN_ID`: Chain ID (97 for BSC Testnet)

## Next Steps

After running the tests:
1. Check the smart account on BSCScan Testnet
2. Verify balances are correct
3. Test actual transactions in the UI
4. Monitor gas funding functionality

## Support

For issues or questions:
- Check the backend API logs
- Verify environment variables are set
- Review the API documentation in `/docs/backend/`


