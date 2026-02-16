import type { SectorStats } from "../api/client";
import { cn } from "../lib/utils";

interface SectorHeatmapProps {
  sectors: SectorStats[];
  onSectorClick?: (sector: string) => void;
}

export default function SectorHeatmap({ sectors, onSectorClick }: SectorHeatmapProps) {
  const maxCount = Math.max(...sectors.map((s) => s.article_count), 1);

  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
      {sectors.map((sector) => {
        const intensity = Math.min(sector.article_count / maxCount, 1);
        const sentimentColor =
          sector.avg_sentiment > 0.05
            ? "var(--color-positive)"
            : sector.avg_sentiment < -0.05
            ? "var(--color-negative)"
            : "var(--color-neutral)";

        return (
          <button
            key={sector.name}
            onClick={() => onSectorClick?.(sector.name)}
            className={cn(
              "p-3 rounded-lg border border-[var(--color-border)] text-left transition-all",
              "hover:border-[var(--color-accent)] hover:scale-[1.02]",
              "bg-[var(--color-bg-secondary)]"
            )}
            style={{
              borderLeftWidth: "3px",
              borderLeftColor: sentimentColor,
            }}
          >
            <div className="text-xs font-semibold text-[var(--color-text-primary)] truncate">
              {sector.name}
            </div>
            <div className="flex items-center gap-2 mt-1">
              <span className="text-lg font-bold text-[var(--color-text-primary)]">
                {sector.article_count}
              </span>
              <span className="text-xs text-[var(--color-text-muted)]">articles</span>
            </div>
            <div
              className="h-1 rounded-full mt-2"
              style={{
                backgroundColor: sentimentColor,
                width: `${intensity * 100}%`,
                opacity: 0.6 + intensity * 0.4,
              }}
            />
          </button>
        );
      })}
    </div>
  );
}
