import { useEffect, useState } from "react";
import { BackendClient } from "../api/backendClient";
import type { JobStatusResponse } from "../api/types";
import { ProgressPanel } from "../components/ProgressPanel";

interface ProgressScreenProps {
  client: BackendClient;
  jobId: string;
  onReady: () => void;
  onBack: () => void;
}

export function ProgressScreen({ client, jobId, onReady, onBack }: ProgressScreenProps) {
  const [job, setJob] = useState<JobStatusResponse | null>(null);

  useEffect(() => {
    let active = true;
    const poll = async () => {
      const status = await client.getJob(jobId);
      if (!active) {
        return;
      }
      setJob(status);
      if (status.phase === "ready") {
        onReady();
      }
    };
    poll();
    const interval = window.setInterval(poll, 1000);
    return () => {
      active = false;
      window.clearInterval(interval);
    };
  }, [client, jobId, onReady]);

  const cancel = async () => {
    const status = await client.cancelJob(jobId);
    setJob(status);
  };

  return (
    <main className="screen">
      <button className="link-button" onClick={onBack}>
        Back
      </button>
      <ProgressPanel job={job} onCancel={cancel} />
    </main>
  );
}

