/** Resolve Python service URLs from .env (supports legacy and canonical names). */
export function pythonServiceUrl(
  canonical: string,
  legacy?: string,
  fallback?: string,
): string {
  return (
    process.env[canonical] ||
    (legacy ? process.env[legacy] : undefined) ||
    fallback ||
    ""
  )
}
