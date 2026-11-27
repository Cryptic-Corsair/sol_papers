import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",
  typescript: {
    ignoreBuildErrors: true,
  },
  reactStrictMode: false,
  // The Next.js dev badge covers the corner of the UI during review.
  devIndicators: false,
  async headers() {
    return [
      {
        // Solved papers are frozen artifacts (papers.lock.json pins sha256).
        // Serve them as immutable so browsers and the CDN never re-validate.
        source: "/papers/:path*",
        headers: [
          {
            key: "Cache-Control",
            value: "public, max-age=31536000, immutable",
          },
          {
            key: "X-Content-Type-Options",
            value: "nosniff",
          },
        ],
      },
    ];
  },
};

export default nextConfig;
