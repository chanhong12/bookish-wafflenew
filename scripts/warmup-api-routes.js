/**
 * Warmup Script for API Routes
 * Pre-compiles API routes on server start to avoid cold start delays
 */

const http = require('http');

const SERVER_URL = process.env.WARMUP_BASE_URL || 'http://localhost:3000';
const DEFAULT_CHAIN_ID = Number(process.env.WARMUP_CHAIN_ID || 11155111);
const DEFAULT_EOA_ADDRESS =
  process.env.WARMUP_EOA_ADDRESS || '0x5E952C8fE763696842bb637861a91d08B237c2a3';
const API_ROUTES = [
  '/api/test',
  `/api/smart-account/create?eoaAddress=${DEFAULT_EOA_ADDRESS}&chainId=${DEFAULT_CHAIN_ID}`,
  `/api/smart-account/convert?eoaAddress=${DEFAULT_EOA_ADDRESS}&chainId=${DEFAULT_CHAIN_ID}`,
  `/api/smart-account/withdraw?eoaAddress=${DEFAULT_EOA_ADDRESS}&chainId=${DEFAULT_CHAIN_ID}`,
];
const REQUEST_TIMEOUT_MS = 10000;
const SERVER_READY_TIMEOUT_MS = 60000;
const SERVER_RETRY_INTERVAL_MS = 3000;
const MAX_SERVER_RETRIES = Math.ceil(SERVER_READY_TIMEOUT_MS / SERVER_RETRY_INTERVAL_MS);

function delay(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function httpRequest(method, path, body) {
  return new Promise((resolve) => {
    const payload = body ? Buffer.from(JSON.stringify(body)) : null;
    const req = http.request(
      `${SERVER_URL}${path}`,
      {
        method,
        headers: payload
          ? {
              'Content-Type': 'application/json',
              'Content-Length': payload.length,
            }
          : undefined,
      },
      (res) => {
        let data = '';
        res.on('data', (chunk) => {
          data += chunk;
        });
        res.on('end', () => {
          resolve({ status: res.statusCode, data });
        });
      }
    );

    req.on('error', (err) => {
      resolve({ status: undefined, error: err.message });
    });

    req.setTimeout(REQUEST_TIMEOUT_MS, () => {
      req.destroy();
      resolve({ status: undefined, error: 'timeout' });
    });

    if (payload) {
      req.write(payload);
    }
    req.end();
  });
}

function warmupRoute(route) {
  return httpRequest('GET', route);
}

async function ensureSmartAccountExists() {
  console.log(`🔄 Ensuring smart account exists for ${DEFAULT_EOA_ADDRESS} (chain ${DEFAULT_CHAIN_ID})...`);
  const createResponse = await httpRequest('POST', '/api/smart-account/create', {
    eoaAddress: DEFAULT_EOA_ADDRESS,
    chainId: DEFAULT_CHAIN_ID,
    userAgent: 'WarmupScript/1.0',
  });

  if (createResponse.error) {
    console.log(`  ⚠️  Smart account creation POST failed: ${createResponse.error}`);
    return false;
  }

  if (createResponse.status && createResponse.status >= 400) {
    console.log(
      `  ⚠️  Smart account creation POST returned status ${createResponse.status}: ${createResponse.data}`
    );
    return false;
  }

  console.log('  ✅ Smart account ensured');
  return true;
}

async function waitForServerReady() {
  console.log('⏳ Waiting for Next.js dev server to become ready...');

  for (let attempt = 1; attempt <= MAX_SERVER_RETRIES; attempt += 1) {
    const result = await warmupRoute('/api/test');

    if (!result.error && result.status && result.status < 500) {
      console.log(`✅ Dev server responded on attempt ${attempt}`);
      return true;
    }

    console.log(
      `  Attempt ${attempt}/${MAX_SERVER_RETRIES} failed (${result.error || `status ${result.status}`} ). Retrying in ${SERVER_RETRY_INTERVAL_MS / 1000}s...`
    );
    await delay(SERVER_RETRY_INTERVAL_MS);
  }

  console.log('❌ Dev server did not respond within the expected timeframe.');
  return false;
}

async function warmupAll() {
  console.log('🔥 Warming up API routes...');
  const start = Date.now();

  const serverReady = await waitForServerReady();
  if (!serverReady) {
    console.log('⚠️  Skipping route warmup because the server is not ready.');
    return;
  }

  await ensureSmartAccountExists();

  for (const route of API_ROUTES) {
    // eslint-disable-next-line no-await-in-loop
    const outcome = await warmupRoute(route);
    if (outcome.error) {
      console.log(`  ⚠️  ${route}: ${outcome.error}`);
    } else {
      console.log(`  ✅ ${route}: ${outcome.status}`);
    }
  }

  const duration = Date.now() - start;
  console.log(`✅ Warmup complete in ${duration}ms`);
}

// Run warmup
warmupAll().catch((err) => {
  console.error('❌ Warmup script failed:', err);
  process.exit(1);
});


