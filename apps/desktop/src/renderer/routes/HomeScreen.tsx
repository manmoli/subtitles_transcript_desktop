import { useState } from "react";
import type { HealthResponse, MediaProbeResponse } from "../api/types";
import { BackendClient } from "../api/backendClient";
import { ErrorBanner } from "../components/ErrorBanner";
import { FilePicker } from "../components/FilePicker";

interface HomeScreenProps {
  client: BackendClient;
  health: HealthResponse | null;
  onJobCreated: (jobId: string) => void;
  onOpenDiagnostics: () => void;
}

export function HomeScreen({ client, health, onJobCreated, onOpenDiagnostics }: HomeScreenProps) {
  const [selectedPath, setSelectedPath] = useState<string | null>(null);
  const [probe, setProbe] = useState<MediaProbeResponse | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const selectFile = async () => {
    setError(null);
    const path = await window.subtitlegen.selectMediaFile();
    if (!path) {
      return;
    }
    setSelectedPath(path);
    setBusy(true);
    try {
      setProbe(await client.probeMedia(path));
    } catch (err) {
      setProbe(null);
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setBusy(false);
    }
  };

  const start = async () => {
    if (!selectedPath) {
      return;
    }
    setBusy(true);
    setError(null);
    try {
      const response = await client.createJob(selectedPath);
      onJobCreated(response.job_id);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    } finally {
      setBusy(false);
    }
  };

  return (
    <main className="screen">
      <section className="intro-band">
        <div>
          <p className="eyebrow">Local Spanish transcription</p>
          <h1>Create DaVinci-ready SRT files</h1>
          <p>Choose a media file, transcribe it offline, review the captions, and export a clean subtitle file.</p>
        </div>
        <button className="secondary" onClick={onOpenDiagnostics}>
          Diagnostics
        </button>
      </section>

      <section className="panel">
        <h2>Source file</h2>
        <FilePicker selectedPath={selectedPath} onSelect={selectFile} />
        {busy ? <p>Working...</p> : null}
        <ErrorBanner message={error} />
        {probe ? (
          <dl className="details-grid">
            <div>
              <dt>Duration</dt>
              <dd>{probe.duration_seconds ? `${Math.round(probe.duration_seconds)}s` : "Unknown"}</dd>
            </div>
            <div>
              <dt>Format</dt>
              <dd>{probe.format_name ?? "Unknown"}</dd>
            </div>
            <div>
              <dt>Audio</dt>
              <dd>{probe.audio_streams[0]?.codec_name ?? "Detected"}</dd>
            </div>
            <div>
              <dt>Backend</dt>
              <dd>{health?.version ?? "Unavailable"}</dd>
            </div>
          </dl>
        ) : null}
        <button className="primary" disabled={!selectedPath || busy || !probe} onClick={start}>
          Start transcription
        </button>
      </section>
    </main>
  );
}

