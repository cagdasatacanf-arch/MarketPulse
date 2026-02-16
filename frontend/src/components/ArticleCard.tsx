import { formatDistanceToNow } from "date-fns";
import { ExternalLink, AlertTriangle } from "lucide-react";
import type { Article } from "../api/client";
import { cn } from "../lib/utils";

interface ArticleCardProps {
  article: Article;
}

function SentimentDot({ score }: { score: number }) {
  const color =
    score > 0.1
      ? "bg-[var(--color-positive)]"
      : score < -0.1
      ? "bg-[var(--color-negative)]"
      : "bg-[var(--color-neutral)]";

  return <span className={cn("inline-block w-2.5 h-2.5 rounded-full", color)} />;
}

export default function ArticleCard({ article }: ArticleCardProps) {
  const timeAgo = formatDistanceToNow(new Date(article.published_at), {
    addSuffix: true,
  });

  return (
    <div
      className={cn(
        "p-4 rounded-lg border transition-colors hover:border-[var(--color-accent)]",
        "bg-[var(--color-bg-secondary)] border-[var(--color-border)]",
        article.urgency && "border-l-4 border-l-[var(--color-urgent)]"
      )}
    >
      {/* Urgency badge */}
      {article.urgency && (
        <div className="flex items-center gap-1.5 mb-2">
          <AlertTriangle size={14} className="text-[var(--color-urgent)]" />
          <span className="text-xs font-semibold text-[var(--color-urgent)] uppercase">
            {article.urgency_reason || "Urgent"}
          </span>
        </div>
      )}

      {/* Title */}
      <a
        href={article.source_url}
        target="_blank"
        rel="noopener noreferrer"
        className="group"
      >
        <h3 className="text-sm font-semibold text-[var(--color-text-primary)] group-hover:text-[var(--color-accent)] line-clamp-2 mb-2">
          {article.title}
          <ExternalLink
            size={12}
            className="inline ml-1 opacity-0 group-hover:opacity-100 transition-opacity"
          />
        </h3>
      </a>

      {/* Summary */}
      {article.summary && (
        <p className="text-xs text-[var(--color-text-secondary)] line-clamp-2 mb-3">
          {article.summary}
        </p>
      )}

      {/* Ticker chips */}
      {article.tickers.length > 0 && (
        <div className="flex flex-wrap gap-1.5 mb-3">
          {article.tickers.map((ticker) => (
            <span
              key={ticker}
              className="px-2 py-0.5 text-xs font-mono font-medium rounded bg-[var(--color-accent)]/10 text-[var(--color-accent)]"
            >
              ${ticker}
            </span>
          ))}
        </div>
      )}

      {/* Meta row */}
      <div className="flex items-center gap-3 text-xs text-[var(--color-text-muted)]">
        <SentimentDot score={article.sentiment_score} />
        <span className="font-medium">{article.source}</span>
        <span>{timeAgo}</span>

        {/* Sector badges */}
        {article.sectors.slice(0, 2).map((sector) => (
          <span
            key={sector}
            className="px-1.5 py-0.5 rounded bg-[var(--color-bg-tertiary)] text-[var(--color-text-muted)]"
          >
            {sector}
          </span>
        ))}

        {/* Relevance score */}
        <span className="ml-auto font-mono">
          {article.relevance_score.toFixed(0)}
        </span>
      </div>
    </div>
  );
}
