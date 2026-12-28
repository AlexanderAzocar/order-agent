/** Placeholder logo. The link around it carries the accessible name. */
export function BrandMark({ className }: { className?: string }) {
  return (
    <svg
      viewBox="0 0 46 46"
      className={className}
      fill="none"
      stroke="currentColor"
      strokeWidth={3}
      strokeLinejoin="round"
      aria-hidden
      focusable="false"
    >
      <rect x="6" y="6" width="34" height="34" rx="9" />
      <path d="M23 16v14" strokeLinecap="round" />
      <path d="M17 22l6-6 6 6" strokeLinecap="round" />
    </svg>
  )
}
