import { useEffect, useState } from "react";
import { BackendClient } from "../api/backendClient";
import type { DiagnosticsResponse } from "../api/types";

interface DiagnosticsScreenProps {
  client: BackendClient;
  onBack: () => void;
}

export function DiagnosticsScreen({ client, onBack }: DiagnosticsScreenProps) {
  const [diagnostics, setDiagnostics] = useState<DiagnosticsResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    client
      .diagnostics()
      .then(setDiagnostics)
      .catch((err) => setError(err instanceof Error ? err.message : String(err)));
  }, [client]);

  return (
    <main className="screen">
      <button className="link-button" onClick={onBack}>
        Back
      </button>
      <section className="panel">
        <h2>Diagnostics</h2>
        {error ? <div className="error-banner">{error}</div> : null}
        <pre className="diagnostics">{diagnostics ? JSON.stringify(diagnostics, null, 2) : "Loading..."}</pre>
      </section>
    </main>
  );
}

