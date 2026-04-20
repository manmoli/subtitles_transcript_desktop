import type { SubtitleCue } from "../api/types";

interface SubtitleTableProps {
  cues: SubtitleCue[];
  onChange: (cues: SubtitleCue[]) => void;
}

export function SubtitleTable({ cues, onChange }: SubtitleTableProps) {
  const updateCue = (index: number, patch: Partial<SubtitleCue>) => {
    onChange(
      cues.map((cue, cueIndex) =>
        cueIndex === index
          ? {
              ...cue,
              ...patch,
              edited: true
            }
          : cue
      )
    );
  };

  return (
    <div className="subtitle-table-wrap">
      <table className="subtitle-table">
        <thead>
          <tr>
            <th>#</th>
            <th>Start ms</th>
            <th>End ms</th>
            <th>Text</th>
          </tr>
        </thead>
        <tbody>
          {cues.map((cue, index) => (
            <tr key={cue.index}>
              <td>{cue.index}</td>
              <td>
                <input
                  type="number"
                  min={0}
                  value={cue.start_ms}
                  onChange={(event) => updateCue(index, { start_ms: Number(event.target.value) })}
                />
              </td>
              <td>
                <input
                  type="number"
                  min={0}
                  value={cue.end_ms}
                  onChange={(event) => updateCue(index, { end_ms: Number(event.target.value) })}
                />
              </td>
              <td>
                <textarea value={cue.text} onChange={(event) => updateCue(index, { text: event.target.value })} />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

