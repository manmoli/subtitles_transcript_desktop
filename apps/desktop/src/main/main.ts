import { app, BrowserWindow } from "electron";
import { BackendProcess } from "./backendProcess";
import { preloadPath, rendererUrl } from "./appPaths";
import { registerIpc } from "./ipc";

let mainWindow: BrowserWindow | null = null;
let backendUrl: string | null = null;
const backend = new BackendProcess();

registerIpc(() => backendUrl);

async function createWindow(): Promise<void> {
  mainWindow = new BrowserWindow({
    width: 1280,
    height: 820,
    minWidth: 980,
    minHeight: 640,
    title: "SubtitleGen2",
    webPreferences: {
      preload: preloadPath(),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: false
    }
  });

  await mainWindow.loadURL(rendererUrl());
}

app.whenReady().then(async () => {
  try {
    backendUrl = await backend.start();
  } catch (error) {
    console.error(error);
  }
  await createWindow();
});

app.on("window-all-closed", () => {
  backend.stop();
  if (process.platform !== "darwin") {
    app.quit();
  }
});

app.on("before-quit", () => {
  backend.stop();
});
