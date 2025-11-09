/**
 * Test API Route
 * GET /api/test
 * Simple test to verify API routes are working
 */

import { NextResponse } from 'next/server';

export async function GET() {
  return NextResponse.json({
    success: true,
    message: 'API routes are working!',
    timestamp: new Date().toISOString(),
  });
}


