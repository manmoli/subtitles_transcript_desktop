import type { SubtitleCue } from "../api/types";

interface SubtitleCueEditorProps {
  cue: SubtitleCue | null;
}

export function SubtitleCueEditor({ cue }: SubtitleCueEditorProps) {
  if (!cue) {
    return (
      <aside className="side-panel">
        <h3>Preview</h3>
        <p>Select or edit rows in the table to prepare the final SRT.</p>
      </aside>
    );
  }

  return (
    <aside className="side-panel">
      <h3>Cue {cue.index}</h3>
      <div className="caption-preview">{cue.text}</div>
      <p>
        {cue.start_ms} ms to {cue.end_ms} ms
      </p>
    </aside>
  );
}

