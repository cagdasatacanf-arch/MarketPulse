import axios from "axios";

const api = axios.create({
  baseURL: "/api",
  timeout: 30000,
  headers: {
    "Content-Type": "application/json",
  },
});

// Types
export interface Article {
  id: string;
  title: string;
  source: string;
  source_url: string;
  published_at: string;
  fetched_at: string;
  summary: string | null;
  tickers: string[];
  sectors: string[];
  themes: string[];
  sentiment_score: number;
  relevance_score: number;
  urgency: boolean;
  urgency_reason: string | null;
  article_type: string;
}

export interface ArticleListResponse {
  articles: Article[];
  total: number;
  page: number;
  page_size: number;
}

export interface Ticker {
  symbol: string;
  company_name: string;
  sector: string | null;
  is_watchlisted: boolean;
  added_at: string;
}

export interface Theme {
  id: string;
  name: string;
  keywords: string[];
  is_active: boolean;
  created_at: string;
}

export interface Feed {
  id: string;
  name: string;
  url: string;
  category: string | null;
  is_active: boolean;
  last_fetched_at: string | null;
  health_status: string;
  created_at: string;
}

export interface TrendingTicker {
  symbol: string;
  mention_count: number;
  avg_sentiment: number;
}

export interface SectorStats {
  name: string;
  article_count: number;
  avg_sentiment: number;
}

export interface Settings {
  feed_refresh_interval: number;
  urgency_notifications: boolean;
  dark_mode: boolean;
  max_articles_per_page: number;
}

export interface SentimentTrend {
  date: string;
  avg_sentiment: number;
  article_count: number;
}

// API functions
export const newsApi = {
  getNews: (params: {
    page?: number;
    page_size?: number;
    sector?: string;
    ticker?: string;
    theme?: string;
    urgency_only?: boolean;
    sort_by?: "relevance" | "date";
    search?: string;
  }) => api.get<ArticleListResponse>("/news", { params }),

  getArticle: (id: string) => api.get<Article>(`/news/${id}`),

  getTrending: (hours?: number) =>
    api.get<TrendingTicker[]>("/news/trending", { params: { hours } }),

  getUrgent: () => api.get<Article[]>("/news/urgent"),
};

export const watchlistApi = {
  getWatchlist: () => api.get<Ticker[]>("/watchlist"),

  addTicker: (data: { symbol: string; company_name: string; sector?: string }) =>
    api.post<Ticker>("/watchlist", data),

  removeTicker: (symbol: string) => api.delete(`/watchlist/${encodeURIComponent(symbol)}`),
};

export const themesApi = {
  getThemes: () => api.get<Theme[]>("/themes"),

  createTheme: (data: { name: string; keywords: string[] }) =>
    api.post<Theme>("/themes", data),

  updateTheme: (id: string, data: Partial<Theme>) =>
    api.put<Theme>(`/themes/${id}`, data),

  deleteTheme: (id: string) => api.delete(`/themes/${id}`),

  getThemeNews: (id: string, page?: number) =>
    api.get<ArticleListResponse>(`/themes/${id}/news`, { params: { page } }),
};

export const sectorsApi = {
  getSectors: () => api.get<SectorStats[]>("/sectors"),

  getSectorNews: (name: string, page?: number) =>
    api.get<ArticleListResponse>(`/sectors/${encodeURIComponent(name)}/news`, { params: { page } }),

  getSectorSentiment: (name: string, days?: number) =>
    api.get<SentimentTrend[]>(`/sectors/${encodeURIComponent(name)}/sentiment`, { params: { days } }),
};

export const feedsApi = {
  getFeeds: () => api.get<Feed[]>("/feeds"),

  addFeed: (data: { name: string; url: string; category?: string }) =>
    api.post<Feed>("/feeds", data),

  deleteFeed: (id: string) => api.delete(`/feeds/${id}`),
};

export const ingestApi = {
  // Waits for every feed, and one slow feed alone can take 30 seconds
  trigger: () => api.post("/ingest", undefined, { timeout: 120_000 }),
};

export const settingsApi = {
  get: () => api.get<Settings>("/settings"),
  update: (data: Partial<Settings>) => api.put<Settings>("/settings", data),
};

export default api;
