import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import "./index.css";
import App from "./App.tsx";

// Initialize dark mode
const stored = localStorage.getItem("marketpulse-theme");
if (stored) {
  const parsed = JSON.parse(stored);
  if (parsed.state?.isDark) {
    document.documentElement.classList.add("dark");
  }
} else {
  document.documentElement.classList.add("dark");
}

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>
);
