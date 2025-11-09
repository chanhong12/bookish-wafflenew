#!/usr/bin/env python3
"""
Quick Smart Account Test - Ethereum Sepolia
Simple script to quickly test smart account creation
Accepts either a private key or EOA address
"""

import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import requests

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SERVER_URL = "http://localhost:3000"
API_BASE_URL = f"{SERVER_URL}/api/smart-account"
CHAIN_ID = 11155111  # Ethereum Sepolia
SERVER_START_TIMEOUT = 120  # seconds
SERVER_POLL_INTERVAL = 2
SERVER_LOG_PATH = PROJECT_ROOT / "tests" / ".quick_test_server.log"
WARMUP_ROUTES = [
    "/api/smart-account/create?eoaAddress=0x0000000000000000000000000000000000000000&chainId=11155111",
    "/api/smart-account/convert?eoaAddress=0x0000000000000000000000000000000000000000&chainId=11155111",
    "/api/smart-account/withdraw?eoaAddress=0x0000000000000000000000000000000000000000&chainId=11155111",
]

try:
    from eth_account import Account
    HAS_ETH_ACCOUNT = True
except ImportError:
    HAS_ETH_ACCOUNT = False
    print("⚠️  Warning: eth-account not installed. Install with: pip install eth-account")
    print("   You can still use this script with an EOA address instead of private key")

def is_server_running() -> bool:
    """Check if the Next.js dev server is responding."""
    try:
        response = requests.get(f"{SERVER_URL}/api/test", timeout=2)
        return response.status_code == 200
    except requests.RequestException:
        return False

def warmup_api_routes():
    """Warm up API routes to avoid cold-start delays."""
    warmup_script = PROJECT_ROOT / "scripts" / "warmup-api-routes.js"
    if warmup_script.exists():
        try:
            subprocess.run(
                ["node", str(warmup_script)],
                cwd=str(PROJECT_ROOT),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True,
            )
            print("🔥 API routes warmed up via warmup script")
            return
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("⚠️  Warmup script failed, falling back to manual warmup")
    for route in WARMUP_ROUTES:
        try:
            requests.get(f"{SERVER_URL}{route}", timeout=5)
        except requests.RequestException:
            pass
    print("🔥 API routes warmed up via direct requests")

def start_dev_server():
    """Start the Next.js dev server and wait until it's ready."""
    log_file = open(SERVER_LOG_PATH, "w", encoding="utf-8")
    print("🚀 Starting Next.js dev server (npm run dev)...")
    try:
        if os.name == "posix":
            process = subprocess.Popen(
                ["npm", "run", "dev"],
                cwd=str(PROJECT_ROOT),
                stdout=log_file,
                stderr=log_file,
                preexec_fn=os.setsid,
            )
        else:
            process = subprocess.Popen(
                ["npm", "run", "dev"],
                cwd=str(PROJECT_ROOT),
                stdout=log_file,
                stderr=log_file,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP,
            )
    except FileNotFoundError:
        log_file.close()
        print("❌ npm not found. Please ensure Node.js and npm are installed.")
        sys.exit(1)
    started_at = time.time()
    while time.time() - started_at < SERVER_START_TIMEOUT:
        if is_server_running():
            print("✅ Next.js dev server is ready")
            warmup_api_routes()
            return process, log_file
        time.sleep(SERVER_POLL_INTERVAL)
    print(f"❌ Timed out after {SERVER_START_TIMEOUT}s waiting for dev server to start.")
    print(f"   Check logs at: {SERVER_LOG_PATH}")
    stop_dev_server((process, log_file), force=True)
    sys.exit(1)

def stop_dev_server(server_context, force: bool = False):
    """Stop the Next.js dev server if this script started it."""
    if not server_context:
        return
    process, log_file = server_context
    try:
        if process and process.poll() is None:
            try:
                if os.name == "posix":
                    os.killpg(os.getpgid(process.pid), signal.SIGTERM)
                else:
                    process.terminate()
                process.wait(timeout=15)
            except (ProcessLookupError, subprocess.TimeoutExpired):
                if os.name == "posix":
                    os.killpg(os.getpgid(process.pid), signal.SIGKILL)
                else:
                    process.kill()
            if not force:
                print("🛑 Stopped Next.js dev server started by this script")
    finally:
        if log_file and not log_file.closed:
            log_file.close()
        if force:
            print("🛑 Dev server terminated due to startup failure")

def ensure_server_running():
    """Ensure the API server is running, starting it if necessary."""
    if is_server_running():
        print("✅ API server already running at http://localhost:3000")
        warmup_api_routes()
        return None
    return start_dev_server()

def get_address_from_input(input_str: str) -> str:
    """Get EOA address from either private key or address"""
    input_str = input_str.strip()
    
    # Add 0x prefix if missing
    if not input_str.startswith("0x"):
        input_str = "0x" + input_str
    
    # Check if it's a private key (64 hex chars = 66 with 0x)
    if len(input_str) == 66:
        if not HAS_ETH_ACCOUNT:
            print("❌ Error: Private key provided but eth-account is not installed")
            print("   Install with: pip install eth-account")
            print("   Or use an EOA address instead")
            sys.exit(1)
        
        try:
            account = Account.from_key(input_str)
            address = account.address
            print(f"🔑 Private key detected, derived address: {address}")
            return address
        except Exception as e:
            print(f"❌ Error: Invalid private key - {e}")
            sys.exit(1)
    
    # Check if it's a valid address (42 chars = 40 hex + 0x)
    elif len(input_str) == 42:
        return input_str
    else:
        print(f"❌ Error: Invalid input length")
        print(f"   Expected: 42 chars (address) or 66 chars (private key)")
        print(f"   Got: {len(input_str)} chars")
        sys.exit(1)

def quick_test(eoa_address: str):
    """Quick test to create a smart account."""
    print("🧪 Quick Smart Account Test")
    print(f"📝 EOA Address: {eoa_address}")
    print()

    server_context = ensure_server_running()

    try:
        print("🔄 Creating smart account...")
        url = f"{API_BASE_URL}/create"
        payload = {
            "eoaAddress": eoa_address,
            "chainId": CHAIN_ID,
            "userAgent": "Python-Quick-Test/1.1",
        }

        response = requests.post(url, json=payload, timeout=20)
        response.raise_for_status()
        data = response.json()

        if data.get("success"):
            smart_account = data.get("smartAccount", {})
            if data.get("alreadyExists"):
                print("✅ Smart Account Already Exists!")
            else:
                print("✅ Smart Account Created Successfully!")
            print(f"   EOA: {smart_account.get('eoaAddress', 'N/A')}")
            print(f"   Smart Account: {smart_account.get('smartAccountAddress', 'N/A')}")
            print(f"   Deployed: {smart_account.get('isDeployed', False)}")
            print(f"   Chain: Ethereum Sepolia (Chain ID: {CHAIN_ID})")
            return True

        error_msg = data.get("error", "Unknown error")
        print(f"❌ Failed: {error_msg}")
        return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Request Error: {e}")
        if server_context is None:
            print("   The API server responded with an error.")
        else:
            print("   The dev server was started automatically by this script; check logs if the error persists.")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False
    finally:
        stop_dev_server(server_context)

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python quick_test.py <private_key_or_address>")
        print()
        print("Examples:")
        print("  # With private key:")
        print("  python quick_test.py 0x1234567890abcdef1234567890abcdef1234567890abcdef1234567890abcdef")
        print()
        print("  # With EOA address:")
        print("  python quick_test.py 0x1234567890123456789012345678901234567890")
        sys.exit(1)
    
    input_value = sys.argv[1]
    eoa_address = get_address_from_input(input_value)
    
    success = quick_test(eoa_address)
    sys.exit(0 if success else 1)

