import { useEffect, useState } from "react";
import { Plus, Trash2, Eye } from "lucide-react";
import { watchlistApi, newsApi, type Ticker, type Article } from "../api/client";
import { useIngestStore } from "../stores/useIngestStore";
import ArticleCard from "../components/ArticleCard";

export default function Watchlist() {
  const ingestCount = useIngestStore((s) => s.ingestCount);
  const [tickers, setTickers] = useState<Ticker[]>([]);
  const [selectedTicker, setSelectedTicker] = useState<string | null>(null);
  const [tickerNews, setTickerNews] = useState<Article[]>([]);
  const [loading, setLoading] = useState(true);
  const [showAddForm, setShowAddForm] = useState(false);
  const [newSymbol, setNewSymbol] = useState("");
  const [newName, setNewName] = useState("");
  const [newSector, setNewSector] = useState("");

  const fetchWatchlist = async () => {
    try {
      const res = await watchlistApi.getWatchlist();
      setTickers(res.data);
    } catch (err) {
      console.error("Failed to fetch watchlist:", err);
    } finally {
      setLoading(false);
    }
  };

  const fetchTickerNews = async (symbol: string) => {
    try {
      const res = await newsApi.getNews({ ticker: symbol, page_size: 10 });
      setTickerNews(res.data.articles);
    } catch (err) {
      console.error("Failed to fetch ticker news:", err);
    }
  };

  const handleAdd = async () => {
    if (!newSymbol || !newName) return;
    try {
      await watchlistApi.addTicker({
        symbol: newSymbol.toUpperCase(),
        company_name: newName,
        sector: newSector || undefined,
      });
      setNewSymbol("");
      setNewName("");
      setNewSector("");
      setShowAddForm(false);
      fetchWatchlist();
    } catch (err) {
      console.error("Failed to add ticker:", err);
    }
  };

  const handleRemove = async (symbol: string) => {
    try {
      await watchlistApi.removeTicker(symbol);
      if (selectedTicker === symbol) {
        setSelectedTicker(null);
        setTickerNews([]);
      }
      fetchWatchlist();
    } catch (err) {
      console.error("Failed to remove ticker:", err);
    }
  };

  useEffect(() => {
    fetchWatchlist();
  }, []);

  useEffect(() => {
    if (selectedTicker) {
      fetchTickerNews(selectedTicker);
    }
  }, [selectedTicker, ingestCount]);

  // Group tickers by sector
  const grouped: Record<string, Ticker[]> = {};
  tickers.forEach((t) => {
    const sector = t.sector || "Other";
    if (!grouped[sector]) grouped[sector] = [];
    grouped[sector].push(t);
  });

  return (
    <div className="max-w-[1200px] mx-auto">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-[var(--color-text-primary)]">Watchlist</h1>
        <button
          onClick={() => setShowAddForm(!showAddForm)}
          className="flex items-center gap-2 px-4 py-2 rounded-lg bg-[var(--color-accent)] text-white text-sm font-medium hover:bg-[var(--color-accent-hover)] transition-colors"
        >
          <Plus size={16} />
          Add Ticker
        </button>
      </div>

      {/* Add form */}
      {showAddForm && (
        <div className="mb-6 p-4 rounded-lg bg-[var(--color-bg-secondary)] border border-[var(--color-border)]">
          <div className="flex gap-3">
            <input
              type="text"
              placeholder="Symbol (e.g., NVDA)"
              value={newSymbol}
              onChange={(e) => setNewSymbol(e.target.value)}
              className="flex-1 px-3 py-2 rounded-lg bg-[var(--color-bg-tertiary)] text-[var(--color-text-primary)] text-sm border border-transparent focus:border-[var(--color-accent)] focus:outline-none"
            />
            <input
              type="text"
              placeholder="Company name"
              value={newName}
              onChange={(e) => setNewName(e.target.value)}
              className="flex-1 px-3 py-2 rounded-lg bg-[var(--color-bg-tertiary)] text-[var(--color-text-primary)] text-sm border border-transparent focus:border-[var(--color-accent)] focus:outline-none"
            />
            <input
              type="text"
              placeholder="Sector (optional)"
              value={newSector}
              onChange={(e) => setNewSector(e.target.value)}
              className="flex-1 px-3 py-2 rounded-lg bg-[var(--color-bg-tertiary)] text-[var(--color-text-primary)] text-sm border border-transparent focus:border-[var(--color-accent)] focus:outline-none"
            />
            <button
              onClick={handleAdd}
              className="px-4 py-2 rounded-lg bg-[var(--color-accent)] text-white text-sm font-medium hover:bg-[var(--color-accent-hover)]"
            >
              Add
            </button>
          </div>
        </div>
      )}

      <div className="flex gap-6">
        {/* Ticker list */}
        <div className="w-80 shrink-0">
          {loading ? (
            <div className="space-y-2">
              {[...Array(5)].map((_, i) => (
                <div key={i} className="h-12 rounded-lg bg-[var(--color-bg-secondary)] animate-pulse" />
              ))}
            </div>
          ) : (
            Object.entries(grouped).map(([sector, sectorTickers]) => (
              <div key={sector} className="mb-4">
                <h3 className="text-xs font-semibold text-[var(--color-text-muted)] uppercase tracking-wider mb-2">
                  {sector}
                </h3>
                <div className="space-y-1">
                  {sectorTickers.map((ticker) => (
                    <div
                      key={ticker.symbol}
                      className={`flex items-center gap-3 p-2.5 rounded-lg cursor-pointer transition-colors ${
                        selectedTicker === ticker.symbol
                          ? "bg-[var(--color-accent)]/10 border border-[var(--color-accent)]/30"
                          : "hover:bg-[var(--color-bg-tertiary)]"
                      }`}
                      onClick={() => setSelectedTicker(ticker.symbol)}
                    >
                      <span className="text-sm font-mono font-semibold text-[var(--color-accent)]">
                        {ticker.symbol}
                      </span>
                      <span className="text-xs text-[var(--color-text-secondary)] truncate flex-1">
                        {ticker.company_name}
                      </span>
                      <button
                        onClick={(e) => {
                          e.stopPropagation();
                          handleRemove(ticker.symbol);
                        }}
                        className="p-1 rounded hover:bg-[var(--color-negative)]/10 text-[var(--color-text-muted)] hover:text-[var(--color-negative)]"
                      >
                        <Trash2 size={14} />
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            ))
          )}
        </div>

        {/* Ticker news */}
        <div className="flex-1 min-w-0">
          {selectedTicker ? (
            <>
              <h2 className="text-lg font-bold text-[var(--color-text-primary)] mb-4">
                News for ${selectedTicker}
              </h2>
              {tickerNews.length === 0 ? (
                <p className="text-sm text-[var(--color-text-muted)]">
                  No articles found for this ticker.
                </p>
              ) : (
                <div className="space-y-3">
                  {tickerNews.map((article) => (
                    <ArticleCard key={article.id} article={article} />
                  ))}
                </div>
              )}
            </>
          ) : (
            <div className="flex flex-col items-center justify-center py-16 text-center">
              <Eye size={48} className="text-[var(--color-text-muted)] mb-4" />
              <p className="text-[var(--color-text-muted)]">
                Select a ticker to view related news
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
