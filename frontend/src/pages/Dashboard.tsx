import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { RefreshCw, AlertTriangle } from "lucide-react";
import ArticleCard from "../components/ArticleCard";
import SectorHeatmap from "../components/SectorHeatmap";
import TrendingSidebar from "../components/TrendingSidebar";
import { useIngestStore } from "../stores/useIngestStore";
import {
  newsApi,
  sectorsApi,
  type Article,
  type SectorStats,
  type TrendingTicker,
} from "../api/client";

export default function Dashboard() {
  const navigate = useNavigate();
  const ingestCount = useIngestStore((s) => s.ingestCount);
  const [articles, setArticles] = useState<Article[]>([]);
  const [urgentArticles, setUrgentArticles] = useState<Article[]>([]);
  const [sectors, setSectors] = useState<SectorStats[]>([]);
  const [trending, setTrending] = useState<TrendingTicker[]>([]);
  const [loading, setLoading] = useState(true);
  const [page, setPage] = useState(1);
  const [total, setTotal] = useState(0);
  const [sortBy, setSortBy] = useState<"relevance" | "date">("relevance");

  const fetchData = async () => {
    setLoading(true);
    try {
      const [newsRes, urgentRes, sectorsRes, trendingRes] = await Promise.allSettled([
        newsApi.getNews({ page, page_size: 20, sort_by: sortBy }),
        newsApi.getUrgent(),
        sectorsApi.getSectors(),
        newsApi.getTrending(24),
      ]);

      if (newsRes.status === "fulfilled") {
        setArticles(newsRes.value.data.articles);
        setTotal(newsRes.value.data.total);
      }
      if (urgentRes.status === "fulfilled") {
        setUrgentArticles(urgentRes.value.data);
      }
      if (sectorsRes.status === "fulfilled") {
        setSectors(sectorsRes.value.data);
      }
      if (trendingRes.status === "fulfilled") {
        setTrending(trendingRes.value.data);
      }
    } catch (err) {
      console.error("Failed to fetch dashboard data:", err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [page, sortBy, ingestCount]);

  return (
    <div className="max-w-[1600px] mx-auto">
      {/* Urgent Alerts Banner */}
      {urgentArticles.length > 0 && (
        <div className="mb-6 p-3 rounded-lg bg-[var(--color-urgent)]/10 border border-[var(--color-urgent)]/30">
          <div className="flex items-center gap-2 mb-2">
            <AlertTriangle size={16} className="text-[var(--color-urgent)]" />
            <span className="text-sm font-semibold text-[var(--color-urgent)]">
              Breaking / Urgent ({urgentArticles.length})
            </span>
          </div>
          <div className="space-y-1">
            {urgentArticles.slice(0, 3).map((article) => (
              <a
                key={article.id}
                href={article.source_url}
                target="_blank"
                rel="noopener noreferrer"
                className="block text-sm text-[var(--color-text-primary)] hover:text-[var(--color-accent)] truncate"
              >
                {article.title}
              </a>
            ))}
          </div>
        </div>
      )}

      <div className="flex gap-6">
        {/* Main content */}
        <div className="flex-1 min-w-0">
          {/* Sector Heatmap */}
          <div className="mb-6">
            <h2 className="text-lg font-bold text-[var(--color-text-primary)] mb-3">
              Sector Overview
            </h2>
            <SectorHeatmap
              sectors={sectors}
              onSectorClick={(sector) => navigate(`/sectors?sector=${encodeURIComponent(sector)}`)}
            />
          </div>

          {/* News Feed */}
          <div>
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-bold text-[var(--color-text-primary)]">
                News Feed
                {total > 0 && (
                  <span className="text-sm font-normal text-[var(--color-text-muted)] ml-2">
                    ({total} articles)
                  </span>
                )}
              </h2>
              <div className="flex items-center gap-2">
                <button
                  onClick={() => setSortBy("relevance")}
                  className={`px-3 py-1.5 text-xs rounded-lg transition-colors ${
                    sortBy === "relevance"
                      ? "bg-[var(--color-accent)] text-white"
                      : "bg-[var(--color-bg-tertiary)] text-[var(--color-text-secondary)] hover:text-[var(--color-text-primary)]"
                  }`}
                >
                  By Relevance
                </button>
                <button
                  onClick={() => setSortBy("date")}
                  className={`px-3 py-1.5 text-xs rounded-lg transition-colors ${
                    sortBy === "date"
                      ? "bg-[var(--color-accent)] text-white"
                      : "bg-[var(--color-bg-tertiary)] text-[var(--color-text-secondary)] hover:text-[var(--color-text-primary)]"
                  }`}
                >
                  By Date
                </button>
                <button
                  onClick={fetchData}
                  className="p-1.5 rounded-lg hover:bg-[var(--color-bg-tertiary)] text-[var(--color-text-muted)]"
                >
                  <RefreshCw size={14} />
                </button>
              </div>
            </div>

            {loading ? (
              <div className="space-y-3">
                {[...Array(5)].map((_, i) => (
                  <div
                    key={i}
                    className="h-32 rounded-lg bg-[var(--color-bg-secondary)] animate-pulse"
                  />
                ))}
              </div>
            ) : articles.length === 0 ? (
              <div className="text-center py-16">
                <p className="text-[var(--color-text-muted)] mb-2">No articles yet</p>
                <p className="text-sm text-[var(--color-text-muted)]">
                  Click the refresh button in the top bar to fetch news from your RSS feeds.
                </p>
              </div>
            ) : (
              <>
                <div className="space-y-3">
                  {articles.map((article) => (
                    <ArticleCard key={article.id} article={article} />
                  ))}
                </div>

                {/* Pagination */}
                {total > 20 && (
                  <div className="flex items-center justify-center gap-2 mt-6">
                    <button
                      onClick={() => setPage((p) => Math.max(1, p - 1))}
                      disabled={page === 1}
                      className="px-3 py-1.5 text-sm rounded-lg bg-[var(--color-bg-tertiary)] text-[var(--color-text-secondary)] disabled:opacity-50"
                    >
                      Previous
                    </button>
                    <span className="text-sm text-[var(--color-text-muted)]">
                      Page {page} of {Math.ceil(total / 20)}
                    </span>
                    <button
                      onClick={() => setPage((p) => p + 1)}
                      disabled={page >= Math.ceil(total / 20)}
                      className="px-3 py-1.5 text-sm rounded-lg bg-[var(--color-bg-tertiary)] text-[var(--color-text-secondary)] disabled:opacity-50"
                    >
                      Next
                    </button>
                  </div>
                )}
              </>
            )}
          </div>
        </div>

        {/* Trending Sidebar */}
        <div className="hidden xl:block w-72 shrink-0">
          <div className="sticky top-0 p-4 rounded-lg bg-[var(--color-bg-secondary)] border border-[var(--color-border)]">
            <TrendingSidebar tickers={trending} />
          </div>
        </div>
      </div>
    </div>
  );
}
