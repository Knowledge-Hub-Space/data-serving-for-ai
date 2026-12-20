import type { NextConfig } from "next"

/** `make site-build` đặt SITE_EXPORT: xuất trang tĩnh ra site/out. SITE_BASE là địa chỉ con, ví dụ "/data-serving-for-ai" trên GitHub Pages. */
const exported: NextConfig = { output: "export", trailingSlash: true, basePath: process.env.SITE_BASE || undefined }

/** Chạy bằng `make web`. Trang tĩnh không có redirects: public/index.html dẫn "/" vào /vi. */
const served: NextConfig = {
  async redirects() {
    return [{ source: "/", destination: "/vi", permanent: false }]
  },
}

const config: NextConfig = {
  ...(process.env.SITE_EXPORT ? exported : served),
  // Docframes packages ship TypeScript source; Next compiles them.
  transpilePackages: [
    "@docframes/content",
    "@docframes/diagram",
    "@docframes/flow",
    "@docframes/i18n",
    "@docframes/icons",
    "@docframes/journey",
    "@docframes/learn",
    "@docframes/motion",
    "@docframes/notebook",
    "@docframes/tokens",
    "@docframes/ui",
  ],
  serverExternalPackages: ["shiki"],
}

export default config
