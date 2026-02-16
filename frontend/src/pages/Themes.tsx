import { useEffect, useState } from "react";
import { Plus, Trash2, Edit2, X, Check } from "lucide-react";
import { themesApi, type Theme, type Article } from "../api/client";
import ArticleCard from "../components/ArticleCard";

export default function Themes() {
  const [themes, setThemes] = useState<Theme[]>([]);
  const [selectedTheme, setSelectedTheme] = useState<Theme | null>(null);
  const [themeNews, setThemeNews] = useState<Article[]>([]);
  const [loading, setLoading] = useState(true);
  const [showAddForm, setShowAddForm] = useState(false);
  const [editingTheme, setEditingTheme] = useState<string | null>(null);
  const [newName, setNewName] = useState("");
  const [newKeywords, setNewKeywords] = useState("");
  const [editKeywords, setEditKeywords] = useState("");

  const fetchThemes = async () => {
    try {
      const res = await themesApi.getThemes();
      setThemes(res.data);
    } catch (err) {
      console.error("Failed to fetch themes:", err);
    } finally {
      setLoading(false);
    }
  };

  const fetchThemeNews = async (id: string) => {
    try {
      const res = await themesApi.getThemeNews(id);
      setThemeNews(res.data.articles);
    } catch (err) {
      console.error("Failed to fetch theme news:", err);
    }
  };

  const handleCreate = async () => {
    if (!newName) return;
    const keywords = newKeywords
      .split(",")
      .map((k) => k.trim())
      .filter(Boolean);
    try {
      await themesApi.createTheme({ name: newName, keywords });
      setNewName("");
      setNewKeywords("");
      setShowAddForm(false);
      fetchThemes();
    } catch (err) {
      console.error("Failed to create theme:", err);
    }
  };

  const handleUpdateKeywords = async (id: string) => {
    const keywords = editKeywords
      .split(",")
      .map((k) => k.trim())
      .filter(Boolean);
    try {
      await themesApi.updateTheme(id, { keywords });
      setEditingTheme(null);
      fetchThemes();
    } catch (err) {
      console.error("Failed to update theme:", err);
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await themesApi.deleteTheme(id);
      if (selectedTheme?.id === id) {
        setSelectedTheme(null);
        setThemeNews([]);
      }
      fetchThemes();
    } catch (err) {
      console.error("Failed to delete theme:", err);
    }
  };

  useEffect(() => {
    fetchThemes();
  }, []);

  useEffect(() => {
    if (selectedTheme) {
      fetchThemeNews(selectedTheme.id);
    }
  }, [selectedTheme]);

  return (
    <div className="max-w-[1200px] mx-auto">
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-[var(--color-text-primary)]">
          Investment Themes
        </h1>
        <button
          onClick={() => setShowAddForm(!showAddForm)}
          className="flex items-center gap-2 px-4 py-2 rounded-lg bg-[var(--color-accent)] text-white text-sm font-medium hover:bg-[var(--color-accent-hover)]"
        >
          <Plus size={16} />
          New Theme
        </button>
      </div>

      {/* Add form */}
      {showAddForm && (
        <div className="mb-6 p-4 rounded-lg bg-[var(--color-bg-secondary)] border border-[var(--color-border)]">
          <div className="space-y-3">
            <input
              type="text"
              placeholder="Theme name (e.g., Nuclear Renaissance)"
              value={newName}
              onChange={(e) => setNewName(e.target.value)}
              className="w-full px-3 py-2 rounded-lg bg-[var(--color-bg-tertiary)] text-[var(--color-text-primary)] text-sm border border-transparent focus:border-[var(--color-accent)] focus:outline-none"
            />
            <input
              type="text"
              placeholder="Keywords (comma-separated, e.g., SMR, nuclear, uranium, NuScale)"
              value={newKeywords}
              onChange={(e) => setNewKeywords(e.target.value)}
              className="w-full px-3 py-2 rounded-lg bg-[var(--color-bg-tertiary)] text-[var(--color-text-primary)] text-sm border border-transparent focus:border-[var(--color-accent)] focus:outline-none"
            />
            <button
              onClick={handleCreate}
              className="px-4 py-2 rounded-lg bg-[var(--color-accent)] text-white text-sm font-medium hover:bg-[var(--color-accent-hover)]"
            >
              Create Theme
            </button>
          </div>
        </div>
      )}

      {/* Theme cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 mb-8">
        {themes.map((theme) => (
          <div
            key={theme.id}
            className={`p-4 rounded-lg border cursor-pointer transition-all ${
              selectedTheme?.id === theme.id
                ? "border-[var(--color-accent)] bg-[var(--color-accent)]/5"
                : "border-[var(--color-border)] bg-[var(--color-bg-secondary)] hover:border-[var(--color-accent)]/50"
            }`}
            onClick={() => setSelectedTheme(theme)}
          >
            <div className="flex items-center justify-between mb-2">
              <h3 className="text-sm font-semibold text-[var(--color-text-primary)]">
                {theme.name}
              </h3>
              <div className="flex gap-1">
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    setEditingTheme(theme.id);
                    setEditKeywords(theme.keywords.join(", "));
                  }}
                  className="p-1 rounded hover:bg-[var(--color-bg-tertiary)] text-[var(--color-text-muted)]"
                >
                  <Edit2 size={12} />
                </button>
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    handleDelete(theme.id);
                  }}
                  className="p-1 rounded hover:bg-[var(--color-negative)]/10 text-[var(--color-text-muted)] hover:text-[var(--color-negative)]"
                >
                  <Trash2 size={12} />
                </button>
              </div>
            </div>

            {editingTheme === theme.id ? (
              <div className="flex gap-2" onClick={(e) => e.stopPropagation()}>
                <input
                  type="text"
                  value={editKeywords}
                  onChange={(e) => setEditKeywords(e.target.value)}
                  className="flex-1 px-2 py-1 rounded text-xs bg-[var(--color-bg-tertiary)] text-[var(--color-text-primary)] border border-transparent focus:border-[var(--color-accent)] focus:outline-none"
                />
                <button
                  onClick={() => handleUpdateKeywords(theme.id)}
                  className="p-1 text-[var(--color-positive)]"
                >
                  <Check size={14} />
                </button>
                <button
                  onClick={() => setEditingTheme(null)}
                  className="p-1 text-[var(--color-text-muted)]"
                >
                  <X size={14} />
                </button>
              </div>
            ) : (
              <div className="flex flex-wrap gap-1">
                {theme.keywords.slice(0, 5).map((kw) => (
                  <span
                    key={kw}
                    className="px-1.5 py-0.5 text-xs rounded bg-[var(--color-bg-tertiary)] text-[var(--color-text-muted)]"
                  >
                    {kw}
                  </span>
                ))}
                {theme.keywords.length > 5 && (
                  <span className="text-xs text-[var(--color-text-muted)]">
                    +{theme.keywords.length - 5} more
                  </span>
                )}
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Theme news */}
      {selectedTheme && (
        <div>
          <h2 className="text-lg font-bold text-[var(--color-text-primary)] mb-4">
            Articles matching "{selectedTheme.name}"
          </h2>
          {themeNews.length === 0 ? (
            <p className="text-sm text-[var(--color-text-muted)]">
              No articles match this theme yet.
            </p>
          ) : (
            <div className="space-y-3">
              {themeNews.map((article) => (
                <ArticleCard key={article.id} article={article} />
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
