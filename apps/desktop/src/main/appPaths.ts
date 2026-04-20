import path from "node:path";
import { app } from "electron";

export function repoRoot(): string {
  return path.resolve(app.getAppPath(), "..", "..");
}

export function backendExecutablePath(): string {
  if (app.isPackaged) {
    return path.join(process.resourcesPath, "backend", "subtitlegen-backend.exe");
  }
  return "python";
}

export function backendWorkingDirectory(): string {
  if (app.isPackaged) {
    return process.resourcesPath;
  }
  return path.join(repoRoot(), "backend");
}

export function backendPythonPath(): string {
  return path.join(repoRoot(), "backend", "src");
}

export function bundledFfmpegDir(): string {
  return app.isPackaged
    ? path.join(process.resourcesPath, "ffmpeg", "win64")
    : path.join(repoRoot(), "resources", "ffmpeg", "win64");
}

export function bundledModelDir(): string {
  return app.isPackaged
    ? path.join(process.resourcesPath, "models", "whisper-large-v3-turbo")
    : path.join(repoRoot(), "resources", "models", "whisper-large-v3-turbo");
}

export function rendererUrl(): string {
  if (app.isPackaged) {
    return `file://${path.join(app.getAppPath(), "apps", "desktop", "dist", "renderer", "index.html")}`;
  }
  return "http://127.0.0.1:5173";
}

export function preloadPath(): string {
  if (app.isPackaged) {
    return path.join(app.getAppPath(), "apps", "desktop", "dist", "preload", "index.js");
  }
  return path.join(app.getAppPath(), "dist", "preload", "index.js");
}
