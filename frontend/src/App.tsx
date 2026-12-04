import { useEffect, useState } from "react";
import { Leaf } from "lucide-react";
import { AboutPage } from "./pages/AboutPage";
import { AnalyzePage } from "./pages/AnalyzePage";
import { AnalyticsPage } from "./pages/AnalyticsPage";
import { HistoryPage } from "./pages/HistoryPage";
import { HomePage } from "./pages/HomePage";
import { ResultsPage } from "./pages/ResultsPage";
import { fetchHealth, type AnalyzeResponse, type HealthResponse } from "./services/api";

type PageKey = "home" | "analyze" | "results" | "history" | "analytics" | "about";

export function App() {
  const [page, setPage] = useState<PageKey>("home");
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [lastResult, setLastResult] = useState<AnalyzeResponse | null>(null);
  const [lastPreviewUrl, setLastPreviewUrl] = useState<string>("");

  useEffect(() => {
    fetchHealth()
      .then(setHealth)
      .catch(() => setHealth({ status: "degraded", model_loaded: false }));
  }, []);

  const navItems: { key: PageKey; label: string }[] = [
    { key: "home", label: "Home" },
    { key: "analyze", label: "Analyze" },
    { key: "results", label: "Results" },
    { key: "history", label: "History" },
    { key: "analytics", label: "Analytics" },
    { key: "about", label: "About" },
  ];

  return (
    <div className="min-h-screen flex flex-col bg-stone-50">
      <header className="border-b border-stone-200 bg-white">
        <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-3 px-4 py-3">
          <button
            type="button"
            onClick={() => setPage("home")}
            className="flex items-center gap-2 text-lg font-bold text-stone-900"
          >
            <Leaf className="h-5 w-5 text-emerald-700" />
            LeafLens AI
          </button>

          <nav className="flex flex-wrap items-center gap-1">
            {navItems.map((item) => (
              <button
                key={item.key}
                type="button"
                onClick={() => setPage(item.key)}
                className={`rounded-lg px-3 py-1.5 text-sm font-medium transition-colors ${
                  page === item.key
                    ? "bg-emerald-700 text-white"
                    : "text-stone-600 hover:bg-stone-100 hover:text-stone-900"
                }`}
              >
                {item.label}
              </button>
            ))}
          </nav>

          <span
            className={`rounded-full px-2.5 py-0.5 text-xs font-semibold ${
              health?.model_loaded
                ? "bg-emerald-100 text-emerald-900"
                : "bg-amber-100 text-amber-900"
            }`}
          >
            {health?.model_loaded ? "Model Ready" : "Model Not Loaded"}
          </span>
        </div>
      </header>

      <main className="mx-auto w-full max-w-5xl flex-1 px-4 py-8">
        {page === "home" && (
          <HomePage
            onStartAnalyze={() => setPage("analyze")}
            onGoAbout={() => setPage("about")}
          />
        )}
        {page === "analyze" && (
          <AnalyzePage
            onResultReady={(res, url) => {
              setLastResult(res);
              setLastPreviewUrl(url);
              setPage("results");
            }}
          />
        )}
        {page === "results" && (
          <ResultsPage
            result={lastResult}
            previewUrl={lastPreviewUrl}
            onAnalyzeAnother={() => setPage("analyze")}
          />
        )}
        {page === "history" && <HistoryPage />}
        {page === "analytics" && <AnalyticsPage />}
        {page === "about" && <AboutPage />}
      </main>
    </div>
  );
}

export default App;
