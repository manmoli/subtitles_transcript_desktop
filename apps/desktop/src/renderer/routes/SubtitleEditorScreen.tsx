import { useEffect, useState } from "react";
import { BackendClient } from "../api/backendClient";
import type { SubtitleCue } from "../api/types";
import { ErrorBanner } from "../components/ErrorBanner";
import { SubtitleCueEditor } from "../components/SubtitleCueEditor";
import { SubtitleTable } from "../components/SubtitleTable";

interface SubtitleEditorScreenProps {
  client: BackendClient;
  jobId: string;
  onExport: (cues: SubtitleCue[]) => void;
  onBack: () => void;
}

export function SubtitleEditorScreen({ client, jobId, onExport, onBack }: SubtitleEditorScreenProps) {
  const [cues, setCues] = useState<SubtitleCue[]>([]);
  const [errors, setErrors] = useState<string[]>([]);
  const [saveError, setSaveError] = useState<string | null>(null);

  useEffect(() => {
    client.getSubtitles(jobId).then((response) => {
      setCues(response.cues);
      setErrors(response.validation_errors);
    });
  }, [client, jobId]);

  const save = async () => {
    setSaveError(null);
    try {
      const response = await client.updateSubtitles(jobId, cues);
      setCues(response.cues);
      setErrors(response.validation_errors);
      if (response.validation_errors.length === 0) {
        onExport(response.cues);
      }
    } catch (err) {
      setSaveError(err instanceof Error ? err.message : String(err));
    }
  };

  return (
    <main className="screen">
      <div className="toolbar">
        <button className="link-button" onClick={onBack}>
          Back
        </button>
        <button className="primary" onClick={save} disabled={cues.length === 0}>
          Continue to export
        </button>
      </div>
      <ErrorBanner message={saveError} />
      {errors.length > 0 ? <div className="error-banner">{errors.join(" | ")}</div> : null}
      <div className="editor-layout">
        <SubtitleTable cues={cues} onChange={setCues} />
        <SubtitleCueEditor cue={cues[0] ?? null} />
      </div>
    </main>
  );
}

