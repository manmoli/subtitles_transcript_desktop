import type { JobStatusResponse } from "../api/types";

interface ProgressPanelProps {
  job: JobStatusResponse | null;
  onCancel: () => void;
}

export function ProgressPanel({ job, onCancel }: ProgressPanelProps) {
  if (!job) {
    return null;
  }
  const percent = Math.round(job.progress * 100);
  const terminal = job.phase === "ready" || job.phase === "failed" || job.phase === "cancelled";

  return (
    <section className="panel">
      <div className="panel-heading">
        <h2>{job.message}</h2>
        <span>{percent}%</span>
      </div>
      <div className="progress-track">
        <div className="progress-fill" style={{ width: `${percent}%` }} />
      </div>
      <dl className="details-grid">
        <div>
          <dt>Phase</dt>
          <dd>{job.phase}</dd>
        </div>
        <div>
          <dt>Device</dt>
          <dd>{job.device ?? "Detecting"}</dd>
        </div>
        <div>
          <dt>Compute</dt>
          <dd>{job.compute_type ?? "Detecting"}</dd>
        </div>
        <div>
          <dt>Elapsed</dt>
          <dd>{Math.round(job.elapsed_seconds)}s</dd>
        </div>
      </dl>
      {job.error ? <div className="error-banner">{job.error}</div> : null}
      {!terminal ? (
        <button className="secondary" onClick={onCancel}>
          Cancel
        </button>
      ) : null}
    </section>
  );
}

