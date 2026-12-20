import type { ComponentProps } from "react"
import type { MDXComponents } from "mdx/types"
import NextLink from "next/link"

/** Link trong bài viết ghi đường dẫn tuyệt đối như "/vi/labs/lab-03". next/link tự thêm địa chỉ con khi deploy ở GitHub Pages. */
function Link({ href = "", ...props }: ComponentProps<"a">) {
  if (href.startsWith("/") && !href.startsWith("//")) return <NextLink href={href} {...props} />
  return <a href={href} {...props} />
}

/** MDX components only this site uses. Add them here; mdx.tsx is synced from the Docframes registry. */
export const siteMdxComponents: MDXComponents = { a: Link }
