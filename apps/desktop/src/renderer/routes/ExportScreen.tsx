import { useState } from "react";
import { BackendClient } from "../api/backendClient";
import type { SubtitleCue } from "../api/types";
import { ErrorBanner } from "../components/ErrorBanner";

interface ExportScreenProps {
  client: BackendClient;
  jobId: string;
  cues: SubtitleCue[];
  onBack: () => void;
}

export function ExportScreen({ client, jobId, cues, onBack }: ExportScreenProps) {
  const [outputPath, setOutputPath] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [exported, setExported] = useState(false);

  const choosePath = async () => {
    const path = await window.subtitlegen.selectSrtOutputPath();
    if (path) {
      setOutputPath(path);
    }
  };

  const exportSrt = async () => {
    if (!outputPath) {
      return;
    }
    setError(null);
    try {
      await client.exportSrt(jobId, outputPath, cues);
      setExported(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    }
  };

  return (
    <main className="screen">
      <button className="link-button" onClick={onBack}>
        Back
      </button>
      <section className="panel">
        <h2>Export SRT</h2>
        <p>{cues.length} cues are ready for DaVinci Resolve.</p>
        <button className="secondary" onClick={choosePath}>
          Choose save location
        </button>
        <div className="selected-path">{outputPath ?? "No output path selected"}</div>
        <ErrorBanner message={error} />
        <button className="primary" disabled={!outputPath} onClick={exportSrt}>
          Export .srt
        </button>
        {exported && outputPath ? (
          <div className="success-box">
            Export completed.
            <button className="link-button" onClick={() => window.subtitlegen.showFileInFolder(outputPath)}>
              Show file
            </button>
          </div>
        ) : null}
      </section>
    </main>
  );
}

