import { useEffect, useState } from "react";
import { settingsApi, type Settings } from "../api/client";
import { useThemeStore } from "../stores/useThemeStore";

export default function SettingsPage() {
  const { isDark, toggleTheme } = useThemeStore();
  const [settings, setSettings] = useState<Partial<Settings>>({});
  const [loading, setLoading] = useState(true);
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    settingsApi.get().then((res) => {
      setSettings(res.data);
      setLoading(false);
    });
  }, []);

  const handleSave = async () => {
    try {
      await settingsApi.update(settings);
      setSaved(true);
      setTimeout(() => setSaved(false), 2000);
    } catch (err) {
      console.error("Failed to save settings:", err);
    }
  };

  if (loading) {
    return (
      <div className="max-w-[800px] mx-auto">
        <div className="h-64 rounded-lg bg-[var(--color-bg-secondary)] animate-pulse" />
      </div>
    );
  }

  return (
    <div className="max-w-[800px] mx-auto">
      <h1 className="text-2xl font-bold text-[var(--color-text-primary)] mb-6">
        Settings
      </h1>

      <div className="space-y-6">
        {/* Appearance */}
        <div className="p-4 rounded-lg bg-[var(--color-bg-secondary)] border border-[var(--color-border)]">
          <h3 className="text-sm font-semibold text-[var(--color-text-primary)] mb-4">
            Appearance
          </h3>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-[var(--color-text-primary)]">Dark Mode</p>
              <p className="text-xs text-[var(--color-text-muted)]">
                Toggle between dark and light theme
              </p>
            </div>
            <button
              onClick={toggleTheme}
              className={`w-12 h-6 rounded-full transition-colors relative ${
                isDark ? "bg-[var(--color-accent)]" : "bg-[var(--color-bg-tertiary)]"
              }`}
            >
              <span
                className={`absolute top-0.5 w-5 h-5 rounded-full bg-white transition-transform ${
                  isDark ? "translate-x-6" : "translate-x-0.5"
                }`}
              />
            </button>
          </div>
        </div>

        {/* Feed settings */}
        <div className="p-4 rounded-lg bg-[var(--color-bg-secondary)] border border-[var(--color-border)]">
          <h3 className="text-sm font-semibold text-[var(--color-text-primary)] mb-4">
            Feed Settings
          </h3>
          <div className="space-y-4">
            <div>
              <label className="text-sm text-[var(--color-text-primary)] block mb-1">
                Refresh Interval (minutes)
              </label>
              <select
                value={settings.feed_refresh_interval || 15}
                onChange={(e) =>
                  setSettings({ ...settings, feed_refresh_interval: parseInt(e.target.value) })
                }
                className="px-3 py-2 rounded-lg bg-[var(--color-bg-tertiary)] text-[var(--color-text-primary)] text-sm border border-transparent focus:border-[var(--color-accent)] focus:outline-none"
              >
                <option value={1}>1 minute</option>
                <option value={5}>5 minutes</option>
                <option value={15}>15 minutes</option>
                <option value={30}>30 minutes</option>
              </select>
            </div>

            <div>
              <label className="text-sm text-[var(--color-text-primary)] block mb-1">
                Articles Per Page
              </label>
              <select
                value={settings.max_articles_per_page || 20}
                onChange={(e) =>
                  setSettings({
                    ...settings,
                    max_articles_per_page: parseInt(e.target.value),
                  })
                }
                className="px-3 py-2 rounded-lg bg-[var(--color-bg-tertiary)] text-[var(--color-text-primary)] text-sm border border-transparent focus:border-[var(--color-accent)] focus:outline-none"
              >
                <option value={10}>10</option>
                <option value={20}>20</option>
                <option value={50}>50</option>
              </select>
            </div>
          </div>
        </div>

        {/* Notifications */}
        <div className="p-4 rounded-lg bg-[var(--color-bg-secondary)] border border-[var(--color-border)]">
          <h3 className="text-sm font-semibold text-[var(--color-text-primary)] mb-4">
            Notifications
          </h3>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm text-[var(--color-text-primary)]">Urgency Alerts</p>
              <p className="text-xs text-[var(--color-text-muted)]">
                Show in-app notifications for urgent/breaking news
              </p>
            </div>
            <button
              onClick={() =>
                setSettings({
                  ...settings,
                  urgency_notifications: !settings.urgency_notifications,
                })
              }
              className={`w-12 h-6 rounded-full transition-colors relative ${
                settings.urgency_notifications
                  ? "bg-[var(--color-accent)]"
                  : "bg-[var(--color-bg-tertiary)]"
              }`}
            >
              <span
                className={`absolute top-0.5 w-5 h-5 rounded-full bg-white transition-transform ${
                  settings.urgency_notifications ? "translate-x-6" : "translate-x-0.5"
                }`}
              />
            </button>
          </div>
        </div>

        {/* Save button */}
        <button
          onClick={handleSave}
          className="px-6 py-2.5 rounded-lg bg-[var(--color-accent)] text-white text-sm font-medium hover:bg-[var(--color-accent-hover)] transition-colors"
        >
          {saved ? "Saved!" : "Save Settings"}
        </button>
      </div>
    </div>
  );
}
