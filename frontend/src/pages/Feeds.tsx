import { useEffect, useState } from "react";
import { Plus, Trash2, Rss, CheckCircle, AlertCircle, Clock } from "lucide-react";
import { feedsApi, type Feed } from "../api/client";
import { useIngestStore } from "../stores/useIngestStore";
import { formatDistanceToNow } from "date-fns";

export default function Feeds() {
  const ingestCount = useIngestStore((s) => s.ingestCount);
  const [feeds, setFeeds] = useState<Feed[]>([]);
  const [loading, setLoading] = useState(true);
  const [showAddForm, setShowAddForm] = useState(false);
  const [newName, setNewName] = useState("");
  const [newUrl, setNewUrl] = useState("");
  const [newCategory, setNewCategory] = useState("");

  const fetchFeeds = async () => {
    try {
      const res = await feedsApi.getFeeds();
      setFeeds(res.data);
    } catch (err) {
      console.error("Failed to fetch feeds:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleAdd = async () => {
    if (!newName || !newUrl) return;
    try {
      await feedsApi.addFeed({
        name: newName,
        url: newUrl,
        category: newCategory || undefined,
      });
      setNewName("");
      setNewUrl("");
      setNewCategory("");
      setShowAddForm(false);
      fetchFeeds();
    } catch (err) {
      console.error("Failed to add feed:", err);
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await feedsApi.deleteFeed(id);
      fetchFeeds();
    } catch (err) {
      console.error("Failed to delete feed:", err);
    }
  };

  useEffect(() => {
    fetchFeeds();
  }, [ingestCount]);

  const healthIcon = (status: string) => {
    switch (status) {
      case "healthy":
        return <CheckCircle size={14} className="text-[var(--color-positive)]" />;
      case "error":
        return <AlertCircle size={14} className="text-[var(--color-negative)]" />;
      case "stale":
        return <Clock size={14} className="text-[var(--color-neutral)]" />;
      default:
        return null;
    }
  };

  // Group by category
  const grouped: Record<string, Feed[]> = {};
  feeds.forEach((f) => {
    const cat = f.category || "Uncategorized";
    if (!grouped[cat]) grouped[cat] = [];
    grouped[cat].push(f);
  });

  return (
    <div className="max-w-[1000px] mx-auto">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-[var(--color-text-primary)]">RSS Feeds</h1>
        <button
          onClick={() => setShowAddForm(!showAddForm)}
          className="flex items-center gap-2 px-4 py-2 rounded-lg bg-[var(--color-accent)] text-white text-sm font-medium hover:bg-[var(--color-accent-hover)]"
        >
          <Plus size={16} />
          Add Feed
        </button>
      </div>

      {/* Add form */}
      {showAddForm && (
        <div className="mb-6 p-4 rounded-lg bg-[var(--color-bg-secondary)] border border-[var(--color-border)]">
          <div className="space-y-3">
            <input
              type="text"
              placeholder="Feed name"
              value={newName}
              onChange={(e) => setNewName(e.target.value)}
              className="w-full px-3 py-2 rounded-lg bg-[var(--color-bg-tertiary)] text-[var(--color-text-primary)] text-sm border border-transparent focus:border-[var(--color-accent)] focus:outline-none"
            />
            <input
              type="url"
              placeholder="Feed URL (RSS/Atom)"
              value={newUrl}
              onChange={(e) => setNewUrl(e.target.value)}
              className="w-full px-3 py-2 rounded-lg bg-[var(--color-bg-tertiary)] text-[var(--color-text-primary)] text-sm border border-transparent focus:border-[var(--color-accent)] focus:outline-none"
            />
            <input
              type="text"
              placeholder="Category (optional)"
              value={newCategory}
              onChange={(e) => setNewCategory(e.target.value)}
              className="w-full px-3 py-2 rounded-lg bg-[var(--color-bg-tertiary)] text-[var(--color-text-primary)] text-sm border border-transparent focus:border-[var(--color-accent)] focus:outline-none"
            />
            <button
              onClick={handleAdd}
              className="px-4 py-2 rounded-lg bg-[var(--color-accent)] text-white text-sm font-medium hover:bg-[var(--color-accent-hover)]"
            >
              Add Feed
            </button>
          </div>
        </div>
      )}

      {loading ? (
        <div className="space-y-3">
          {[...Array(5)].map((_, i) => (
            <div key={i} className="h-16 rounded-lg bg-[var(--color-bg-secondary)] animate-pulse" />
          ))}
        </div>
      ) : (
        Object.entries(grouped).map(([category, catFeeds]) => (
          <div key={category} className="mb-6">
            <h3 className="text-xs font-semibold text-[var(--color-text-muted)] uppercase tracking-wider mb-3">
              {category} ({catFeeds.length})
            </h3>
            <div className="space-y-2">
              {catFeeds.map((feed) => (
                <div
                  key={feed.id}
                  className="flex items-center gap-3 p-3 rounded-lg bg-[var(--color-bg-secondary)] border border-[var(--color-border)]"
                >
                  <Rss size={16} className="text-[var(--color-accent)] shrink-0" />
                  <div className="flex-1 min-w-0">
                    <div className="text-sm font-medium text-[var(--color-text-primary)]">
                      {feed.name}
                    </div>
                    <div className="text-xs text-[var(--color-text-muted)] truncate">
                      {feed.url}
                    </div>
                  </div>
                  <div className="flex items-center gap-2 shrink-0">
                    {healthIcon(feed.health_status)}
                    {feed.last_fetched_at && (
                      <span className="text-xs text-[var(--color-text-muted)]">
                        {formatDistanceToNow(new Date(feed.last_fetched_at), {
                          addSuffix: true,
                        })}
                      </span>
                    )}
                    <button
                      onClick={() => handleDelete(feed.id)}
                      className="p-1 rounded hover:bg-[var(--color-negative)]/10 text-[var(--color-text-muted)] hover:text-[var(--color-negative)]"
                    >
                      <Trash2 size={14} />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        ))
      )}
    </div>
  );
}
