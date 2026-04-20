import { contextBridge, ipcRenderer } from "electron";

contextBridge.exposeInMainWorld("subtitlegen", {
  getBackendUrl: (): Promise<string | null> => ipcRenderer.invoke("backend:getUrl"),
  selectMediaFile: (): Promise<string | null> => ipcRenderer.invoke("dialog:selectMediaFile"),
  selectSrtOutputPath: (defaultPath?: string): Promise<string | null> => ipcRenderer.invoke("dialog:selectSrtOutputPath", defaultPath),
  showFileInFolder: (path: string): Promise<void> => ipcRenderer.invoke("shell:showFileInFolder", path)
});

