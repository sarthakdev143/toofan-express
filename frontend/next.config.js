'use client';

/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  async rewrites() {
    return [
      { source: '/api/:path*', destination: 'http://localhost:8001/api/:path*' },
      { source: '/api/v1/palette/:path*', destination: 'http://localhost:8002/api/v1/palette/:path*' },
      { source: '/api/v1/layout/:path*', destination: 'http://localhost:8003/api/v1/layout/:path*' },
      { source: '/api/v1/pages/:path*', destination: 'http://localhost:8004/api/v1/pages/:path*' },
      { source: '/api/v1/export/:path*', destination: 'http://localhost:8005/api/v1/export/:path*' },
      { source: '/api/v1/dashboard/:path*', destination: 'http://localhost:8007/api/v1/dashboard/:path*' },
      { source: '/api/v1/users/:path*', destination: 'http://localhost:8008/api/v1/users/:path*' },
      { source: '/api/v1/auth/:path*', destination: 'http://localhost:8008/api/v1/auth/:path*' },
    ];
  },
};

module.exports = nextConfig;
