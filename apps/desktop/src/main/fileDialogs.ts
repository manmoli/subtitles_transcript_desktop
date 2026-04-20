import { dialog, shell } from "electron";

export async function selectMediaFile(): Promise<string | null> {
  const result = await dialog.showOpenDialog({
    title: "Select audio or video",
    properties: ["openFile"],
    filters: [
      { name: "Media", extensions: ["mp4", "mov", "mkv", "webm", "wav", "mp3", "m4a", "aac", "flac", "ogg", "wma"] },
      { name: "All files", extensions: ["*"] }
    ]
  });
  if (result.canceled || result.filePaths.length === 0) {
    return null;
  }
  return result.filePaths[0];
}

export async function selectSrtOutputPath(defaultPath?: string): Promise<string | null> {
  const result = await dialog.showSaveDialog({
    title: "Save SRT",
    defaultPath,
    filters: [{ name: "SubRip subtitles", extensions: ["srt"] }]
  });
  if (result.canceled || !result.filePath) {
    return null;
  }
  return result.filePath.endsWith(".srt") ? result.filePath : `${result.filePath}.srt`;
}

export function showFileInFolder(path: string): void {
  shell.showItemInFolder(path);
}

