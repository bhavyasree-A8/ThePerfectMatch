import { useId } from "react";

interface BrandSymbolProps {
  className?: string;
}

/**
 * Four-point sculpted geometric brand mark inspired by the supplied logo symbol,
 * rendered in refined violet/indigo for crisp legibility on light surfaces.
 */
export function BrandSymbol({ className = "h-8 w-8" }: BrandSymbolProps) {
  const gradientId = useId();

  return (
    <svg
      viewBox="0 0 64 64"
      fill="none"
      aria-hidden="true"
      className={className}
    >
      <defs>
        <linearGradient id={gradientId} x1="8" y1="6" x2="56" y2="58" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#6C55E8" />
          <stop offset="55%" stopColor="#4F3CC9" />
          <stop offset="100%" stopColor="#17152D" />
        </linearGradient>
      </defs>

      {/* Outer sculpted four-point rounded star silhouette */}
      <path
        d="M32 4C36.8 4 38.7 15.2 42.6 19.8C46.5 24.4 59 26.2 59 31.8C59 37.4 46.5 39.2 42.6 43.8C38.7 48.4 36.8 60 32 60C27.2 60 25.3 48.4 21.4 43.8C17.5 39.2 5 37.4 5 31.8C5 26.2 17.5 24.4 21.4 19.8C25.3 15.2 27.2 4 32 4Z"
        fill={`url(#${gradientId})`}
      />

      {/* Sweeping ribbon cutouts echoing the reference mark */}
      <path
        d="M9.5 33.6C17.8 29.2 25.6 25.4 29.4 18.2C31.7 13.8 32.1 9.1 32 4.8"
        stroke="#FFFFFF"
        strokeWidth="2.4"
        strokeLinecap="round"
        strokeOpacity="0.9"
      />
      <path
        d="M22.4 20.6C25.9 25.3 27.4 27.9 31.5 28.4C35.8 28.9 37.2 22.8 37.5 14.5"
        stroke="#FFFFFF"
        strokeWidth="2.1"
        strokeLinecap="round"
        strokeOpacity="0.88"
      />
      <path
        d="M57.5 33.4C49.5 31.1 42.3 33.1 38.4 39.6C35.8 43.9 35.1 51.3 33.2 59.2"
        stroke="#FFFFFF"
        strokeWidth="2.4"
        strokeLinecap="round"
        strokeOpacity="0.9"
      />
      <path
        d="M20.5 42.6C26.4 39.8 31.2 43.6 31.8 59.2"
        stroke="#FFFFFF"
        strokeWidth="2.1"
        strokeLinecap="round"
        strokeOpacity="0.86"
      />
    </svg>
  );
}

interface BrandWordmarkProps {
  showTagline?: boolean;
  size?: "sm" | "md" | "lg";
}

export function BrandMark({ showTagline = false, size = "md" }: BrandWordmarkProps) {
  const symbolSizes = {
    sm: "h-7 w-7",
    md: "h-8 w-8 sm:h-9 sm:w-9",
    lg: "h-10 w-10 sm:h-11 sm:w-11",
  }[size];

  const textSizes = {
    sm: "text-sm",
    md: "text-base sm:text-[17px]",
    lg: "text-xl sm:text-2xl",
  }[size];

  return (
    <span className="inline-flex items-center gap-2.5">
      <BrandSymbol className={`${symbolSizes} shrink-0`} />
      <span className="flex flex-col">
        <span
          className={`${textSizes} font-semibold tracking-[-0.03em] text-[#17152D] leading-none`}
        >
          ThePerfectMatch<span className="text-[#6C55E8]">.</span>
        </span>
        {showTagline && (
          <span className="mt-1 text-[11px] font-medium tracking-tight text-[#5E5A7B]">
            Explainable Career Matching
          </span>
        )}
      </span>
    </span>
  );
}
