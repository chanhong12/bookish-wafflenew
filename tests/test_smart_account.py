#!/usr/bin/env python3
"""
Smart Account Test Script for Ethereum Sepolia
Tests the smart account backend API endpoints
"""

import requests
import json
import time
from web3 import Web3
from eth_account import Account
from typing import Dict, Optional

# Configuration
SEPOLIA_RPC = "https://rpc.sepolia.org"
API_BASE_URL = "http://localhost:3000/api/smart-account"
CHAIN_ID = 11155111  # Ethereum Sepolia

# Test wallet private key (for testing only - use a test wallet!)
# WARNING: Never use a wallet with real funds for testing
TEST_PRIVATE_KEY = "0x" + "0" * 64  # Replace with your test wallet private key

# Token addresses on Ethereum Sepolia
USDC_ADDRESS = "0xcac524bca292aaade2df8a05cc58f0a65b1b3bb9"


class SmartAccountTester:
    def __init__(self, private_key: str, rpc_url: str = SEPOLIA_RPC):
        """Initialize the tester with a wallet"""
        self.w3 = Web3(Web3.HTTPProvider(rpc_url))
        self.account = Account.from_key(private_key)
        self.address = self.account.address
        self.chain_id = CHAIN_ID
        
        print(f"✅ Connected to Ethereum Sepolia")
        print(f"📝 Test Wallet: {self.address}")
        print(f"💰 Balance: {self.w3.from_wei(self.w3.eth.get_balance(self.address), 'ether')} ETH")
        print()

    def create_smart_account(self) -> Optional[Dict]:
        """Create a smart account for the test wallet"""
        print("🔄 Creating smart account...")
        
        url = f"{API_BASE_URL}/create"
        payload = {
            "eoaAddress": self.address,
            "chainId": self.chain_id,
            "userAgent": "Python-Test-Script/1.0",
            "walletName": "Test Wallet"
        }
        
        try:
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get("success"):
                smart_account = data.get("smartAccount", {})
                print(f"✅ Smart Account Created!")
                print(f"   EOA: {smart_account.get('eoaAddress', 'N/A')}")
                print(f"   Smart Account: {smart_account.get('smartAccountAddress', 'N/A')}")
                print(f"   Deployed: {smart_account.get('isDeployed', False)}")
                print()
                return smart_account
            else:
                print(f"❌ Failed: {data.get('error', 'Unknown error')}")
                return None
        except requests.exceptions.RequestException as e:
            print(f"❌ Request failed: {e}")
            return None

    def get_smart_account(self) -> Optional[Dict]:
        """Get existing smart account info"""
        print("🔍 Fetching smart account info...")
        
        url = f"{API_BASE_URL}/create"
        params = {
            "eoaAddress": self.address,
            "chainId": self.chain_id
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get("success"):
                smart_account = data.get("smartAccount", {})
                print(f"✅ Smart Account Found!")
                print(f"   Smart Account: {smart_account.get('smartAccountAddress', 'N/A')}")
                return smart_account
            else:
                print(f"ℹ️  No smart account found (this is OK if not created yet)")
                return None
        except requests.exceptions.RequestException as e:
            print(f"❌ Request failed: {e}")
            return None

    def check_conversion_status(self) -> Optional[Dict]:
        """Check conversion status"""
        print("🔍 Checking conversion status...")
        
        url = f"{API_BASE_URL}/convert"
        params = {
            "eoaAddress": self.address,
            "chainId": self.chain_id
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get("success"):
                status = data.get("status", {})
                print(f"✅ Conversion Status:")
                print(f"   Has Gas: {status.get('hasGas', False)}")
                print(f"   Has USDC: {status.get('hasUSDT', False)}")
                print(f"   EOA USDC: {Web3.from_wei(int(status.get('eoaUSDTBalance', 0)), 'ether')}")
                print(f"   Smart Account USDC: {Web3.from_wei(int(status.get('smartAccountUSDTBalance', 0)), 'ether')}")
                print(f"   Smart Account BNB: {Web3.from_wei(int(status.get('smartAccountBNBBalance', 0)), 'ether')}")
                print(f"   Needs Gas Funding: {status.get('needsGasFunding', False)}")
                print()
                return status
            else:
                print(f"❌ Failed: {data.get('error', 'Unknown error')}")
                return None
        except requests.exceptions.RequestException as e:
            print(f"❌ Request failed: {e}")
            return None

    def prepare_conversion(self, amount: Optional[str] = None) -> Optional[Dict]:
        """Prepare conversion transaction"""
        print(f"🔄 Preparing conversion{' (amount: ' + amount + ')' if amount else ' (all)'}...")
        
        url = f"{API_BASE_URL}/convert"
        payload = {
            "eoaAddress": self.address,
            "chainId": self.chain_id
        }
        if amount:
            payload["amount"] = amount
        
        try:
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get("success"):
                print(f"✅ Conversion Prepared!")
                if data.get("gasFunded"):
                    print(f"   ⚡ Gas funded: 0.001 BNB")
                tx = data.get("transferTransaction", {})
                print(f"   To: {tx.get('to', 'N/A')}")
                print(f"   Gas Limit: {tx.get('gasLimit', 'N/A')}")
                print()
                return data
            else:
                print(f"❌ Failed: {data.get('error', 'Unknown error')}")
                return None
        except requests.exceptions.RequestException as e:
            print(f"❌ Request failed: {e}")
            return None

    def check_withdrawal_status(self) -> Optional[Dict]:
        """Check withdrawal status"""
        print("🔍 Checking withdrawal status...")
        
        url = f"{API_BASE_URL}/withdraw"
        params = {
            "eoaAddress": self.address,
            "chainId": self.chain_id
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get("success"):
                status = data.get("status", {})
                print(f"✅ Withdrawal Status:")
                print(f"   Has Gas: {status.get('hasGas', False)}")
                print(f"   Has USDC: {status.get('hasUSDT', False)}")
                print(f"   Smart Account USDC: {Web3.from_wei(int(status.get('smartAccountUSDTBalance', 0)), 'ether')}")
                print(f"   Can Withdraw: {status.get('canWithdraw', False)}")
                print()
                return status
            else:
                print(f"❌ Failed: {data.get('error', 'Unknown error')}")
                return None
        except requests.exceptions.RequestException as e:
            print(f"❌ Request failed: {e}")
            return None

    def prepare_withdrawal(self, amount: Optional[str] = None, withdraw_all: bool = False) -> Optional[Dict]:
        """Prepare withdrawal transaction"""
        print(f"🔄 Preparing withdrawal{' (all)' if withdraw_all else (' (amount: ' + amount + ')' if amount else '')}...")
        
        url = f"{API_BASE_URL}/withdraw"
        payload = {
            "eoaAddress": self.address,
            "chainId": self.chain_id,
            "withdrawAll": withdraw_all
        }
        if amount and not withdraw_all:
            payload["amount"] = amount
        
        try:
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data.get("success"):
                print(f"✅ Withdrawal Prepared!")
                user_op = data.get("userOperation", {})
                if user_op:
                    print(f"   Sender: {user_op.get('sender', 'N/A')}")
                    print(f"   Call Gas Limit: {user_op.get('callGasLimit', 'N/A')}")
                print()
                return data
            else:
                print(f"❌ Failed: {data.get('error', 'Unknown error')}")
                return None
        except requests.exceptions.RequestException as e:
            print(f"❌ Request failed: {e}")
            return None

    def get_usdc_balance(self, address: str) -> float:
        """Get USDC balance for an address"""
        # ERC20 balanceOf ABI
        abi = [
            {
                "constant": True,
                "inputs": [{"name": "_owner", "type": "address"}],
                "name": "balanceOf",
                "outputs": [{"name": "balance", "type": "uint256"}],
                "type": "function"
            }
        ]
        
        contract = self.w3.eth.contract(address=Web3.to_checksum_address(USDC_ADDRESS), abi=abi)
        balance = contract.functions.balanceOf(Web3.to_checksum_address(address)).call()
        return float(Web3.from_wei(balance, 'ether'))

    def run_full_test(self):
        """Run a complete test suite"""
        print("=" * 60)
        print("🧪 SMART ACCOUNT TEST SUITE - Ethereum Sepolia")
        print("=" * 60)
        print()
        
        # Step 1: Check if smart account exists
        smart_account = self.get_smart_account()
        
        # Step 2: Create smart account if it doesn't exist
        if not smart_account:
            smart_account = self.create_smart_account()
            if not smart_account:
                print("❌ Cannot proceed without smart account")
                return
            time.sleep(2)  # Wait a bit for the account to be stored
        
        # Step 3: Check conversion status
        conversion_status = self.check_conversion_status()
        
        # Step 4: Check withdrawal status
        withdrawal_status = self.check_withdrawal_status()
        
        # Step 5: Test conversion preparation (if has USDC)
        if conversion_status and conversion_status.get("hasUSDT"):
            print("💡 EOA has USDC, testing conversion preparation...")
            self.prepare_conversion()
        else:
            print("ℹ️  No USDC in EOA to convert")
        
        # Step 6: Test withdrawal preparation (if smart account has USDC)
        if withdrawal_status and withdrawal_status.get("hasUSDT"):
            print("💡 Smart Account has USDC, testing withdrawal preparation...")
            self.prepare_withdrawal(withdraw_all=True)
        else:
            print("ℹ️  No USDC in Smart Account to withdraw")
        
        print()
        print("=" * 60)
        print("✅ TEST SUITE COMPLETED")
        print("=" * 60)


def main():
    """Main function"""
    import sys
    
    # Check if private key is provided
    if len(sys.argv) > 1:
        private_key = sys.argv[1]
        if not private_key.startswith("0x"):
            private_key = "0x" + private_key
    else:
        print("⚠️  WARNING: No private key provided!")
        print("Usage: python test_smart_account.py <private_key>")
        print()
        print("Using default test key (will fail if not configured)")
        private_key = TEST_PRIVATE_KEY
    
    # Check if API server is running
    try:
        response = requests.get("http://localhost:3000", timeout=2)
        print("✅ API server is running")
    except:
        print("❌ ERROR: API server is not running!")
        print("Please start the Next.js dev server first:")
        print("  npm run dev")
        return
    
    print()
    
    # Initialize tester
    tester = SmartAccountTester(private_key)
    
    # Run tests
    tester.run_full_test()


if __name__ == "__main__":
    main()


