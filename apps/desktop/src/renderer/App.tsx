import { useEffect, useMemo, useState } from "react";
import { BackendClient } from "./api/backendClient";
import type { HealthResponse, SubtitleCue } from "./api/types";
import { DiagnosticsScreen } from "./routes/DiagnosticsScreen";
import { ExportScreen } from "./routes/ExportScreen";
import { HomeScreen } from "./routes/HomeScreen";
import { ProgressScreen } from "./routes/ProgressScreen";
import { SubtitleEditorScreen } from "./routes/SubtitleEditorScreen";

type Screen = "home" | "progress" | "editor" | "export" | "diagnostics";

export function App() {
  const [backendUrl, setBackendUrl] = useState<string | null>(null);
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [jobId, setJobId] = useState<string | null>(null);
  const [exportCues, setExportCues] = useState<SubtitleCue[]>([]);
  const [screen, setScreen] = useState<Screen>("home");
  const [startupError, setStartupError] = useState<string | null>(null);

  useEffect(() => {
    window.subtitlegen
      .getBackendUrl()
      .then((url) => {
        if (!url) {
          throw new Error("Backend did not start. Check Python, dependencies, and diagnostics logs.");
        }
        setBackendUrl(url);
      })
      .catch((error) => setStartupError(error instanceof Error ? error.message : String(error)));
  }, []);

  const client = useMemo(() => (backendUrl ? new BackendClient(backendUrl) : null), [backendUrl]);

  useEffect(() => {
    if (!client) {
      return;
    }
    client.health().then(setHealth).catch((error) => setStartupError(error instanceof Error ? error.message : String(error)));
  }, [client]);

  if (!client) {
    return (
      <main className="screen">
        <section className="panel">
          <h1>SubtitleGen2</h1>
          <p>Starting local backend...</p>
          {startupError ? <div className="error-banner">{startupError}</div> : null}
        </section>
      </main>
    );
  }

  if (screen === "diagnostics") {
    return <DiagnosticsScreen client={client} onBack={() => setScreen("home")} />;
  }

  if (screen === "progress" && jobId) {
    return <ProgressScreen client={client} jobId={jobId} onReady={() => setScreen("editor")} onBack={() => setScreen("home")} />;
  }

  if (screen === "editor" && jobId) {
    return (
      <SubtitleEditorScreen
        client={client}
        jobId={jobId}
        onBack={() => setScreen("home")}
        onExport={(cues) => {
          setExportCues(cues);
          setScreen("export");
        }}
      />
    );
  }

  if (screen === "export" && jobId) {
    return <ExportScreen client={client} jobId={jobId} cues={exportCues} onBack={() => setScreen("editor")} />;
  }

  return (
    <HomeScreen
      client={client}
      health={health}
      onOpenDiagnostics={() => setScreen("diagnostics")}
      onJobCreated={(createdJobId) => {
        setJobId(createdJobId);
        setScreen("progress");
      }}
    />
  );
}

