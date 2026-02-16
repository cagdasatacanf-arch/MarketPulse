import type { TrendingTicker } from "../api/client";
import { cn } from "../lib/utils";
import { TrendingUp } from "lucide-react";

interface TrendingSidebarProps {
  tickers: TrendingTicker[];
}

export default function TrendingSidebar({ tickers }: TrendingSidebarProps) {
  if (tickers.length === 0) {
    return (
      <div className="text-center py-8 text-[var(--color-text-muted)] text-sm">
        No trending tickers yet. Try refreshing feeds.
      </div>
    );
  }

  return (
    <div className="space-y-2">
      <div className="flex items-center gap-2 mb-3">
        <TrendingUp size={16} className="text-[var(--color-accent)]" />
        <h3 className="text-sm font-semibold text-[var(--color-text-primary)]">
          Trending Tickers (24h)
        </h3>
      </div>

      {tickers.map((ticker, idx) => {
        const sentimentColor =
          ticker.avg_sentiment > 0.1
            ? "text-[var(--color-positive)]"
            : ticker.avg_sentiment < -0.1
            ? "text-[var(--color-negative)]"
            : "text-[var(--color-text-muted)]";

        return (
          <div
            key={ticker.symbol}
            className="flex items-center gap-3 p-2 rounded-lg hover:bg-[var(--color-bg-tertiary)] transition-colors"
          >
            <span className="text-xs font-mono text-[var(--color-text-muted)] w-5">
              {idx + 1}
            </span>
            <span className="text-sm font-semibold font-mono text-[var(--color-accent)]">
              ${ticker.symbol}
            </span>
            <div className="flex-1" />
            <span className="text-xs text-[var(--color-text-muted)]">
              {ticker.mention_count}x
            </span>
            <span className={cn("text-xs font-mono", sentimentColor)}>
              {ticker.avg_sentiment > 0 ? "+" : ""}
              {ticker.avg_sentiment.toFixed(2)}
            </span>
          </div>
        );
      })}
    </div>
  );
}
