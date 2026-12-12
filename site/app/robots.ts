import type { MetadataRoute } from "next";
// Indexed only once SITE_PUBLIC=1 is set on the host.
export default function robots(): MetadataRoute.Robots {
  return process.env.SITE_PUBLIC === "1"
    ? { rules: { userAgent: "*", allow: "/", disallow: ["/welcome", "/api/"] } }
    : { rules: { userAgent: "*", disallow: "/" } };
}
