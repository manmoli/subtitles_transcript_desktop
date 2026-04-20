import type {
  CreateJobResponse,
  DiagnosticsResponse,
  ExportSrtResponse,
  HealthResponse,
  JobStatusResponse,
  MediaProbeResponse,
  SubtitleCue,
  SubtitleListResponse
} from "./types";

export class BackendClient {
  constructor(private readonly baseUrl: string) {}

  async health(): Promise<HealthResponse> {
    return this.get("/health");
  }

  async diagnostics(): Promise<DiagnosticsResponse> {
    return this.get("/diagnostics");
  }

  async probeMedia(inputPath: string): Promise<MediaProbeResponse> {
    return this.post("/media/probe", { input_path: inputPath });
  }

  async createJob(inputPath: string): Promise<CreateJobResponse> {
    return this.post("/jobs", { input_path: inputPath });
  }

  async getJob(jobId: string): Promise<JobStatusResponse> {
    return this.get(`/jobs/${jobId}`);
  }

  async cancelJob(jobId: string): Promise<JobStatusResponse> {
    return this.post(`/jobs/${jobId}/cancel`, {});
  }

  async getSubtitles(jobId: string): Promise<SubtitleListResponse> {
    return this.get(`/jobs/${jobId}/subtitles`);
  }

  async updateSubtitles(jobId: string, cues: SubtitleCue[]): Promise<SubtitleListResponse> {
    return this.patch(`/jobs/${jobId}/subtitles`, { cues });
  }

  async exportSrt(jobId: string, outputPath: string, cues: SubtitleCue[]): Promise<ExportSrtResponse> {
    return this.post(`/jobs/${jobId}/export`, { output_path: outputPath, cues });
  }

  private async get<T>(path: string): Promise<T> {
    return this.request(path, { method: "GET" });
  }

  private async post<T>(path: string, body: unknown): Promise<T> {
    return this.request(path, { method: "POST", body: JSON.stringify(body) });
  }

  private async patch<T>(path: string, body: unknown): Promise<T> {
    return this.request(path, { method: "PATCH", body: JSON.stringify(body) });
  }

  private async request<T>(path: string, init: RequestInit): Promise<T> {
    const response = await fetch(`${this.baseUrl}${path}`, {
      ...init,
      headers: {
        "Content-Type": "application/json"
      }
    });
    if (!response.ok) {
      let detail = response.statusText;
      try {
        const payload = await response.json();
        detail = typeof payload.detail === "string" ? payload.detail : JSON.stringify(payload.detail ?? payload);
      } catch {
        detail = await response.text();
      }
      throw new Error(detail);
    }
    return response.json() as Promise<T>;
  }
}
