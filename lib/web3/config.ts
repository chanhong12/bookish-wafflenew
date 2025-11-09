'use client';

import { createConfig, http, type CreateConnectorFn } from 'wagmi';
import { sepolia } from 'wagmi/chains';
import { injected, walletConnect, metaMask } from 'wagmi/connectors';

// Supported chains - Ethereum Sepolia testnet only
export const supportedChains = [
  sepolia,
] as const;

// Project ID for WalletConnect/Reown
// Validate that we have a real project ID, not a placeholder
const envProjectId = process.env.NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID || '';
const placeholderValues = ['your-walletconnect-project-id-here', 'placeholder', 'your-walletconnect'];
const isValidProjectId = envProjectId && 
  envProjectId.length > 10 && 
  !placeholderValues.some(placeholder => envProjectId.toLowerCase().includes(placeholder.toLowerCase()));

const projectId = isValidProjectId 
  ? envProjectId 
  : '1478687c5ec68d46a47d17c941950005'; // Fallback to default project ID

// Singleton connectors to prevent re-initialization
let connectorsInstance: CreateConnectorFn[] | null = null;

function createConnectors(): CreateConnectorFn[] {
  if (connectorsInstance) {
    return connectorsInstance;
  }
  
  connectorsInstance = [
    metaMask(),
    injected({ target: 'metaMask' }),
    walletConnect({ 
      projectId,
      showQrModal: true,
      metadata: {
        name: 'RVMplus Dapps',
        description: 'Progressive Web App for cryptocurrency payments',
        url: typeof window !== 'undefined' ? window.location.origin : 'https://clkhoo5211.github.io/bookish-waffle',
        icons: ['https://clkhoo5211.github.io/bookish-waffle/icon-192.png'],
      },
    }),
  ];
  
  return connectorsInstance;
}

// Sepolia RPC endpoints (multiple for redundancy)
const SEPOLIA_RPC_URLS = [
  process.env.NEXT_PUBLIC_SEPOLIA_RPC_URL || 'https://rpc.sepolia.org',
  'https://1rpc.io/sepolia',
  'https://endpoints.omniatech.io/v1/eth/sepolia/public',
];

// Create wagmi config with singleton connectors - BSC ONLY
export const wagmiConfig = createConfig({
  chains: [sepolia],
  connectors: createConnectors(),
  transports: {
    [sepolia.id]: http(SEPOLIA_RPC_URLS[0], {
      batch: true,
      retryCount: 3,
    }),
  },
});

// Note: Reown AppKit integration will be configured separately
// when WalletConnect project ID is available

