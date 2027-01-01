import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";
import {
  sectorsApi,
  type SectorStats,
  type SentimentTrend,
  type Article,
} from "../api/client";
import { useIngestStore } from "../stores/useIngestStore";
import ArticleCard from "../components/ArticleCard";
import SectorHeatmap from "../components/SectorHeatmap";

export default function Sectors() {
  const [searchParams, setSearchParams] = useSearchParams();
  const ingestCount = useIngestStore((s) => s.ingestCount);
  const [sectors, setSectors] = useState<SectorStats[]>([]);
  const [selectedSector, setSelectedSector] = useState<string | null>(
    searchParams.get("sector")
  );
  const [sectorNews, setSectorNews] = useState<Article[]>([]);
  const [sentimentTrend, setSentimentTrend] = useState<SentimentTrend[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    sectorsApi.getSectors().then((res) => {
      setSectors(res.data);
      setLoading(false);
    });
  }, [ingestCount]);

  useEffect(() => {
    if (selectedSector) {
      setSearchParams({ sector: selectedSector });
      Promise.all([
        sectorsApi.getSectorNews(selectedSector),
        sectorsApi.getSectorSentiment(selectedSector, 7),
      ]).then(([newsRes, sentimentRes]) => {
        setSectorNews(newsRes.data.articles);
        setSentimentTrend(sentimentRes.data);
      });
    }
  }, [selectedSector, ingestCount]);

  const handleSectorClick = (sector: string) => {
    setSelectedSector(sector);
  };

  return (
    <div className="max-w-[1200px] mx-auto">
      <h1 className="text-2xl font-bold text-[var(--color-text-primary)] mb-6">
        Sectors
      </h1>

      {/* Heatmap */}
      {!loading && (
        <div className="mb-8">
          <SectorHeatmap sectors={sectors} onSectorClick={handleSectorClick} />
        </div>
      )}

      {/* Selected sector detail */}
      {selectedSector && (
        <div>
          <h2 className="text-lg font-bold text-[var(--color-text-primary)] mb-4">
            {selectedSector}
          </h2>

          {/* Sentiment chart */}
          {sentimentTrend.length > 0 && (
            <div className="mb-6 p-4 rounded-lg bg-[var(--color-bg-secondary)] border border-[var(--color-border)]">
              <h3 className="text-sm font-semibold text-[var(--color-text-secondary)] mb-3">
                7-Day Sentiment Trend
              </h3>
              <ResponsiveContainer width="100%" height={200}>
                <LineChart data={sentimentTrend}>
                  <XAxis
                    dataKey="date"
                    tick={{ fontSize: 11, fill: "var(--color-text-muted)" }}
                    tickFormatter={(v) => v.slice(5)}
                  />
                  <YAxis
                    tick={{ fontSize: 11, fill: "var(--color-text-muted)" }}
                    domain={[-1, 1]}
                  />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: "var(--color-bg-secondary)",
                      border: "1px solid var(--color-border)",
                      borderRadius: "8px",
                      fontSize: "12px",
                    }}
                  />
                  <Line
                    type="monotone"
                    dataKey="avg_sentiment"
                    stroke="var(--color-accent)"
                    strokeWidth={2}
                    dot={false}
                  />
                </LineChart>
              </ResponsiveContainer>
            </div>
          )}

          {/* Sector news */}
          <div className="space-y-3">
            {sectorNews.length === 0 ? (
              <p className="text-sm text-[var(--color-text-muted)]">
                No articles found for this sector.
              </p>
            ) : (
              sectorNews.map((article) => (
                <ArticleCard key={article.id} article={article} />
              ))
            )}
          </div>
        </div>
      )}
    </div>
  );
}
