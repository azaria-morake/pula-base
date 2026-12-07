/** @type {import('next').NextConfig} */
const backendOrigin = process.env.BACKEND_INTERNAL_URL || 'http://127.0.0.1:8002';

const nextConfig = {
  reactStrictMode: true,
  experimental: {
    proxyTimeout: 120000,
  },
  async rewrites() {
    return [
      {
        source: '/api/v1/:path*',
        destination: `${backendOrigin}/api/v1/:path*`,
      },
      {
        source: '/uploads/:path*',
        destination: `${backendOrigin}/uploads/:path*`,
      },
    ];
  },
};

module.exports = nextConfig;
