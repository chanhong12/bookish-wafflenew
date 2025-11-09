'use client';

import { useEffect, useState } from 'react';
import { useAccount, useChainId, useSwitchChain, useDisconnect } from 'wagmi';
import { AlertCircle, RefreshCw, X } from 'lucide-react';

const SEPOLIA_CHAIN_ID = 11155111;
const SEPOLIA_HEX = '0xaa36a7';

export function NetworkChecker() {
  const { isConnected } = useAccount();
  const chainId = useChainId();
  const { switchChain, isPending } = useSwitchChain();
  const { disconnect } = useDisconnect();
  const [showPrompt, setShowPrompt] = useState(false);
  const [isAddingNetwork, setIsAddingNetwork] = useState(false);
  const [hasDisconnected, setHasDisconnected] = useState(false);

  const isCorrectNetwork = chainId === SEPOLIA_CHAIN_ID;

  useEffect(() => {
    if (isConnected && !isCorrectNetwork && !hasDisconnected) {
      setShowPrompt(true);
      const disconnectTimer = setTimeout(() => {
        if (!isCorrectNetwork) {
          disconnect();
          setHasDisconnected(true);
        }
      }, 3000);

      return () => clearTimeout(disconnectTimer);
    }

    if (isCorrectNetwork) {
      setShowPrompt(false);
      setHasDisconnected(false);
    }
  }, [isConnected, isCorrectNetwork, chainId, disconnect, hasDisconnected]);

  const handleSwitchNetwork = async () => {
    try {
      if (switchChain) {
        switchChain({ chainId: SEPOLIA_CHAIN_ID });
      }
    } catch (error: any) {
      console.error('Switch network error:', error);
      if (error?.code === 4902 || error?.message?.includes('Unrecognized chain')) {
        await handleAddNetwork();
      }
    }
  };

  const handleAddNetwork = async () => {
    const ethereum = (window as any).ethereum;
    if (!ethereum) {
      alert('Please install a wallet like MetaMask to add networks.');
      return;
    }

    setIsAddingNetwork(true);
    try {
      await ethereum.request({
        method: 'wallet_addEthereumChain',
        params: [
          {
            chainId: SEPOLIA_HEX,
            chainName: 'Ethereum Sepolia',
            nativeCurrency: {
              name: 'Sepolia Ether',
              symbol: 'SEP',
              decimals: 18,
            },
            rpcUrls: [
              'https://rpc.sepolia.org',
              'https://1rpc.io/sepolia',
              'https://endpoints.omniatech.io/v1/eth/sepolia/public',
            ],
            blockExplorerUrls: ['https://sepolia.etherscan.io'],
          },
        ],
      });
      setShowPrompt(false);
    } catch (error: unknown) {
      console.error('Add network error:', error);
      const errorMessage = error instanceof Error ? error.message : 'Unknown error';
      alert(`Failed to add Ethereum Sepolia. Please add it manually in your wallet settings. Error: ${errorMessage}`);
    } finally {
      setIsAddingNetwork(false);
    }
  };

  const handleDisconnectNow = () => {
    disconnect();
    setHasDisconnected(true);
    setShowPrompt(false);
  };

  if (!showPrompt) return null;

  return (
    <>
      <div className="fixed inset-0 bg-black/60 backdrop-blur-sm z-[9998]" />
      <div className="fixed inset-0 z-[9999] flex items-center justify-center p-4">
        <div className="max-w-md w-full bg-white rounded-3xl shadow-2xl border-4 border-red-500 animate-pulse-slow">
          <div className="bg-gradient-to-r from-red-500 to-orange-500 p-6 rounded-t-3xl">
            <div className="flex items-center gap-3 text-white">
              <div className="flex-shrink-0 w-16 h-16 bg-white/20 rounded-full flex items-center justify-center">
                <AlertCircle className="w-10 h-10" />
              </div>
              <div>
                <h2 className="text-2xl font-bold">Wrong Network!</h2>
                <p className="text-white/90 text-sm mt-1">Action Required</p>
              </div>
            </div>
          </div>

          <div className="p-6 space-y-4">
            <div className="bg-red-50 border-2 border-red-200 rounded-xl p-4">
              <p className="text-red-900 font-semibold mb-2">⛔ You are connected to the wrong network</p>
              <p className="text-red-700 text-sm">
                Current Network: <strong>Chain ID {chainId}</strong>
              </p>
            </div>

            <div className="bg-teal-50 border-2 border-teal-200 rounded-xl p-4">
              <p className="text-teal-900 font-semibold mb-2">✅ Required Network:</p>
              <p className="text-teal-700 text-sm">
                <strong>Ethereum Sepolia</strong>
              </p>
              <p className="text-teal-600 text-xs mt-1">Chain ID: 11155111</p>
            </div>

            <div className="bg-yellow-50 border-2 border-yellow-200 rounded-xl p-4">
              <p className="text-yellow-900 font-semibold mb-2">⚠️ Wallet will auto-disconnect in 3 seconds</p>
              <p className="text-yellow-700 text-sm">
                Please switch your network now to continue using RVMPlus Dapps
              </p>
            </div>

            <div className="space-y-3 pt-2">
              <button
                onClick={handleSwitchNetwork}
                disabled={isPending || isAddingNetwork}
                className="w-full py-4 bg-teal-600 text-white rounded-xl font-bold text-lg hover:bg-teal-700 transition-colors disabled:opacity-50 flex items-center justify-center gap-3 shadow-lg"
              >
                {isPending || isAddingNetwork ? (
                  <>
                    <RefreshCw className="w-6 h-6 animate-spin" />
                    Switching Network...
                  </>
                ) : (
                  <>🔄 Switch to Ethereum Sepolia</>
                )}
              </button>

              <button
                onClick={handleDisconnectNow}
                className="w-full py-3 bg-gray-600 text-white rounded-xl font-semibold hover:bg-gray-700 transition-colors flex items-center justify-center gap-2"
              >
                <X className="w-5 h-5" />
                Disconnect Wallet
              </button>

              <p className="text-center text-xs text-gray-500 mt-4">
                💡 Tip: Set your wallet to Ethereum Sepolia before connecting
              </p>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
