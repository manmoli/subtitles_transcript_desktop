import { ChildProcessWithoutNullStreams, spawn } from "node:child_process";
import net from "node:net";
import { app } from "electron";
import { backendExecutablePath, backendPythonPath, backendWorkingDirectory, bundledFfmpegDir, bundledModelDir } from "./appPaths";

export class BackendProcess {
  private child: ChildProcessWithoutNullStreams | null = null;
  private port = 8765;

  async start(): Promise<string> {
    this.port = await findOpenPort(8765);
    const url = `http://127.0.0.1:${this.port}`;

    const candidates = app.isPackaged
      ? [{ executable: backendExecutablePath(), args: [] }]
      : backendDevCandidates(this.port);

    let lastError: unknown;
    for (const candidate of candidates) {
      try {
        this.launch(candidate.executable, candidate.args);
        await waitForHealth(url, this.child);
        return url;
      } catch (error) {
        lastError = error;
        this.stop();
      }
    }

    throw new Error(`Backend did not start: ${String(lastError)}`);
  }

  stop(): void {
    if (this.child && !this.child.killed) {
      this.child.kill();
    }
    this.child = null;
  }

  private launch(executable: string, args: string[]): void {
    const env: NodeJS.ProcessEnv = {
      ...process.env,
      SUBTITLEGEN_PORT: String(this.port),
      SUBTITLEGEN_FFMPEG_DIR: bundledFfmpegDir(),
      PYTHONPATH: app.isPackaged ? process.env.PYTHONPATH : backendPythonPath()
    };
    if (app.isPackaged) {
      env.SUBTITLEGEN_MODEL_DIR = bundledModelDir();
    }

    this.child = spawn(executable, args, {
      cwd: backendWorkingDirectory(),
      env,
      windowsHide: true
    });

    this.child.stdout.on("data", (chunk: Buffer) => {
      console.log(`[backend] ${chunk.toString().trim()}`);
    });
    this.child.stderr.on("data", (chunk: Buffer) => {
      console.error(`[backend] ${chunk.toString().trim()}`);
    });
    this.child.on("exit", (code) => {
      console.log(`[backend] exited code=${code}`);
    });
    this.child.on("error", (error) => {
      console.error(`[backend] failed ${error.message}`);
    });
  }
}

function backendDevCandidates(port: number): Array<{ executable: string; args: string[] }> {
  const uvicornArgs = ["-m", "uvicorn", "subtitlegen.main:app", "--host", "127.0.0.1", "--port", String(port)];
  if (process.env.SUBTITLEGEN_PYTHON) {
    return [{ executable: process.env.SUBTITLEGEN_PYTHON, args: uvicornArgs }];
  }
  return [
    { executable: "python", args: uvicornArgs },
    { executable: "py", args: ["-3.12", ...uvicornArgs] },
    { executable: "py", args: ["-3.11", ...uvicornArgs] }
  ];
}

async function findOpenPort(startPort: number): Promise<number> {
  for (let port = startPort; port < startPort + 100; port += 1) {
    if (await canListen(port)) {
      return port;
    }
  }
  throw new Error("Could not find an open backend port");
}

function canListen(port: number): Promise<boolean> {
  return new Promise((resolve) => {
    const server = net.createServer();
    server.once("error", () => resolve(false));
    server.once("listening", () => {
      server.close(() => resolve(true));
    });
    server.listen(port, "127.0.0.1");
  });
}

async function waitForHealth(baseUrl: string, child: ChildProcessWithoutNullStreams | null): Promise<void> {
  const deadline = Date.now() + (app.isPackaged ? 90_000 : 12_000);
  let lastError: unknown;
  let exited = false;
  let processError: Error | null = null;
  child?.once("exit", () => {
    exited = true;
  });
  child?.once("error", (error) => {
    processError = error;
  });
  while (Date.now() < deadline) {
    if (processError) {
      throw processError;
    }
    if (exited) {
      throw new Error("Backend process exited before becoming healthy");
    }
    try {
      const response = await fetch(`${baseUrl}/health`);
      if (response.ok) {
        return;
      }
    } catch (error) {
      lastError = error;
    }
    await new Promise((resolve) => setTimeout(resolve, 500));
  }
  throw new Error(`Backend did not become healthy: ${String(lastError)}`);
}
