import { create } from "zustand";
import { persist } from "zustand/middleware";

interface ThemeStore {
  isDark: boolean;
  toggleTheme: () => void;
}

export const useThemeStore = create<ThemeStore>()(
  persist(
    (set) => ({
      isDark: true, // Default to dark mode
      toggleTheme: () =>
        set((state) => {
          const newDark = !state.isDark;
          document.documentElement.classList.toggle("dark", newDark);
          return { isDark: newDark };
        }),
    }),
    {
      name: "marketpulse-theme",
      onRehydrateStorage: () => (state) => {
        if (state) {
          document.documentElement.classList.toggle("dark", state.isDark);
        }
      },
    }
  )
);
