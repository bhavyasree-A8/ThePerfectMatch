/**
 * Validates and sanitizes an internal redirect target (`next` query parameter)
 * to prevent open redirects to external domains or protocol-relative URLs.
 */
export function sanitizeNextPath(rawNext: string | null | undefined, fallback = "/"): string {
  if (!rawNext) {
    return fallback;
  }

  const trimmed = rawNext.trim();
  if (!trimmed.startsWith("/")) {
    return fallback;
  }
  if (trimmed.startsWith("//") || trimmed.startsWith("/\\") || trimmed.includes("\\")) {
    return fallback;
  }
  // Reject scheme-like prefixes even after a leading slash or encoded control chars
  if (/^\/[a-zA-Z][a-zA-Z0-9+.-]*:/.test(trimmed)) {
    return fallback;
  }

  try {
    const parsed = new URL(trimmed, "https://app.theperfectmatch.local");
    if (parsed.origin !== "https://app.theperfectmatch.local") {
      return fallback;
    }
    const normalized = `${parsed.pathname}${parsed.search}${parsed.hash}`;
    if (parsed.pathname === "/auth") {
      return fallback;
    }
    return normalized || fallback;
  } catch {
    return fallback;
  }
}
