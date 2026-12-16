import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",
  reactStrictMode: false,
  poweredByHeader: false,
  // pdf.js is also used server-side (the paper assistant's text extractor).
  // Bundling it into the server chunks breaks its fake-worker import; as an
  // external it loads straight from node_modules and works like under bun.
  serverExternalPackages: ["pdfjs-dist", "@napi-rs/canvas"],
  // The fake worker is imported at runtime by path, which the dependency
  // tracer cannot see — include it explicitly or the standalone build runs
  // the assistant without its worker module. The PDFs and the agent docs
  // are the same story: the assistant reads /public papers, /qp, /ms and
  // docs/agent off disk at request time, and deployed lambdas (Vercel)
  // otherwise contain none of them — extraction and the persona would both
  // break there.
  outputFileTracingIncludes: {
    "/api/assistant": [
      "./node_modules/pdfjs-dist/legacy/build/pdf.worker.mjs",
      "./public/papers/**/*",
      "./public/qp/**/*",
      "./public/ms/**/*",
      "./docs/agent/**/*",
    ],
  },
  // The Next.js dev badge covers the corner of the UI during review.
  devIndicators: false,
  // The preview environment loads the dev server through the sandbox's
  // preview host (preview-*.space-z.ai) while Next.js dev serves it from
  // localhost — without this allowlist every static asset fetch logs a
  // cross-origin warning and future Next majors will refuse it.
  allowedDevOrigins: ["preview-*.space-z.ai"],
  async headers() {
    return [
      {
        // Solved papers are frozen artifacts (papers.lock.json pins sha256).
        // Serve them as immutable so browsers and the CDN never re-validate.
        // They are also view-in-reader-only content: keep them out of search
        // indexes (src/proxy.ts additionally refuses non-site fetches).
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
          {
            key: "X-Robots-Tag",
            value: "noindex, nofollow",
          },
        ],
      },
      {
        // The blank question papers are frozen too (qp.lock.json) and just
        // as immutable once published.
        source: "/qp/:path*",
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
