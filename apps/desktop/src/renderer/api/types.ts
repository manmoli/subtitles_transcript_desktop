export type JobPhase =
  | "queued"
  | "probing"
  | "extracting_audio"
  | "loading_model"
  | "transcribing"
  | "generating_subtitles"
  | "ready"
  | "failed"
  | "cancelled";

export interface HealthResponse {
  ok: boolean;
  version: string;
  model_name: string;
  model_path: string;
  ffmpeg_path: string;
  ffprobe_path: string;
  log_file: string;
}

export interface MediaStreamInfo {
  codec_type: string;
  codec_name: string | null;
  duration_seconds: number | null;
  sample_rate: number | null;
  channels: number | null;
}

export interface MediaProbeResponse {
  input_path: string;
  duration_seconds: number | null;
  format_name: string | null;
  audio_streams: MediaStreamInfo[];
}

export interface CreateJobResponse {
  job_id: string;
  status_url: string;
}

export interface JobStatusResponse {
  job_id: string;
  phase: JobPhase;
  progress: number;
  message: string;
  input_path: string;
  created_at: string;
  updated_at: string;
  elapsed_seconds: number;
  device: string | null;
  compute_type: string | null;
  error: string | null;
  cue_count: number;
}

export interface SubtitleCue {
  index: number;
  start_ms: number;
  end_ms: number;
  text: string;
  edited: boolean;
  confidence: number | null;
}

export interface SubtitleListResponse {
  job_id: string;
  cues: SubtitleCue[];
  validation_errors: string[];
}

export interface ExportSrtResponse {
  output_path: string;
  cue_count: number;
}

export interface DiagnosticsResponse {
  app_version: string;
  python_version: string;
  platform: string;
  ffmpeg: Record<string, unknown>;
  ffprobe: Record<string, unknown>;
  gpu: Record<string, unknown>;
  model: Record<string, unknown>;
  paths: Record<string, string>;
  recent_errors: string[];
}

declare global {
  interface Window {
    subtitlegen: {
      getBackendUrl: () => Promise<string | null>;
      selectMediaFile: () => Promise<string | null>;
      selectSrtOutputPath: (defaultPath?: string) => Promise<string | null>;
      showFileInFolder: (path: string) => Promise<void>;
    };
  }
}

