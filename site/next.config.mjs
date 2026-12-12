/** @type {import('next').NextConfig} */
const nextConfig = {
  async headers() {
    // Until SITE_PUBLIC=1 is set on the host, keep every page out of search engines.
    if (process.env.SITE_PUBLIC === "1") return [];
    return [{ source: "/:path*", headers: [{ key: "X-Robots-Tag", value: "noindex, nofollow" }] }];
  },
};
export default nextConfig;
