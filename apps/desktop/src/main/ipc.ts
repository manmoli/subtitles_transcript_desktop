import { ipcMain } from "electron";
import { selectMediaFile, selectSrtOutputPath, showFileInFolder } from "./fileDialogs";

export function registerIpc(getBackendUrl: () => string | null): void {
  ipcMain.handle("backend:getUrl", () => getBackendUrl());
  ipcMain.handle("dialog:selectMediaFile", () => selectMediaFile());
  ipcMain.handle("dialog:selectSrtOutputPath", (_event, defaultPath?: string) => selectSrtOutputPath(defaultPath));
  ipcMain.handle("shell:showFileInFolder", (_event, path: string) => showFileInFolder(path));
}

